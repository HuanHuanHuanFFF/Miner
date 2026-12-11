"""Prove forced cuts with exact rank shelves; analytic phases are veto hints only."""
from collections import Counter
from contextlib import ExitStack
import ctypes as ct
import gzip
import json
import numpy as np
import platform
from tempfile import TemporaryDirectory
from time import perf_counter

from common import HERE, LANES, tools, oracle, cohort_base, SHA, W, PTR, UINT, DPTR
from solver import solve, verify_cut

MICRO=128
MIN=2048
EXPS=tuple(range(-5,3))


class ExactSubset:
    def __init__(self,lib,lane,e):
        self.lib=lib; self.lane=lane; self.base=cohort_base(e)
        self.cache={}
        self.dist=np.empty((W//MICRO,2),dtype=np.float64)
        self.at=np.empty((W//MICRO,2),dtype=np.uint32)
        lib.rp_phases(lane,e,MICRO,self.dist.ctypes.data_as(DPTR),self.at.ctypes.data_as(PTR))
    def sample(self, start, width):
        xs={start+(i*(width-1))//8 for i in range(9)}
        step=width//8
        for i in range(8):
            a=(start+step*i)//MICRO
            b=a+step//MICRO
            q=self.dist[a:b].argmin(axis=0)
            xs.update((int(self.at[a+q[0],0]),int(self.at[a+q[1],1])))
        xs=sorted(xs)
        new=[x for x in xs if x not in self.cache]
        if new:
            words=(UINT*len(new))()
            self.lib.rp_subset(self.lane,self.base,len(new),(UINT*len(new))(*new),words)
            self.cache.update(zip(new,words))
        return [x-start for x in xs],[self.cache[x] for x in xs]


def disjoint(cuts):
    """Greedy interval stabbing; the picked cut-obligations are disjoint."""
    chosen=[]; previous=-1
    for nth,left,right in sorted(cuts,key=lambda q:(q[2],q[1],q[0])):
        if left>previous:
            chosen.append(nth)
            previous=right
    return chosen


def enumerate_cuts(lib, trace):
    cells={}
    for k in (0,1,2,3,4):
        for e in EXPS:
            ts=perf_counter()
            lane=ExactSubset(lib,k,e)
            cache={}
            def test(p,a,n):
                key=p,a,n
                if key not in cache:
                    x,y=lane.sample(a,n)
                    ref=y[0]
                    hit=solve(x,[z-ref for z in y],p,optimize=False)
                    if hit["kind"]=="cut":
                        xs,ys,ws=hit["witness"]
                        exact=(xs,tuple(z+ref for z in ys),ws)
                        verify_cut(exact,p)
                        tid=len(trace)
                        trace.append([p,k,e,a,n,*exact])
                    else:
                        tid=None
                    cache[key]=(hit["kind"],tid)
                return cache[key]
            def tree(p):
                v=Counter(); nodes=[(0,W)]; queue=[]; widths=Counter()
                while nodes:
                    a,n=nodes.pop()
                    kind,tid=test(p,a,n)
                    v[kind]+=1
                    if kind=="cut":
                        tx=trace[tid][5]
                        queue.append((tid,a+tx[0]+1,a+tx[-1]))
                        if n//2>=MIN:
                            nodes.extend(((a+n//2,n//2),(a,n//2)))
                        else:
                            widths[n//2]+=2
                    else:
                        widths[n]+=1
                count=sum(widths.values())
                assert count==v["cut"]+1
                return {"dyadic_leaves_lb":count,"actual_test_status":v,
                        "minimum_leaf_width_census_nominal":widths,
                        "disjoint_obligation_count":len(disjoint(queue)),
                        "disjoint_witness_ids":disjoint(queue)}
            def mixed(a,n):
                z3,_=test(3,a,n)
                if z3=="cut":
                    return (mixed(a,n//2)+mixed(a+n//2,n//2)) if n//2>=MIN else 24
                z2,_=test(2,a,n)
                # Either one cubic 16 B or two or more pieces >=24 B.
                return 16 if z2=="cut" else 12

            y={str(p):tree(p) for p in (2,3)}
            y["mixed_literal_payload_lb"]=mixed(0,W)
            y["exact_c_calls_unique"]=len(lane.cache)
            y["seconds"]=round(perf_counter()-ts,3)
            cells[f"{LANES[k]}/{e}"]=y
            print(LANES[k],e,y["2"]["dyadic_leaves_lb"],y["3"]["dyadic_leaves_lb"],
                  y["exact_c_calls_unique"],y["seconds"],flush=True)
    return cells


def budget(cells):
    asm=json.loads((HERE.parent/"footprint-budget/result.json").read_bytes())
    base=asm["base_total_linked_bytes"]
    result={}
    for p in (2,3):
        k=str(p)
        dy=sum(d[k]["dyadic_leaves_lb"] for d in cells.values())
        seg=len(LANES)+sum(d[k]["disjoint_obligation_count"] for d in cells.values())
        test={}
        for n in (4,6,8,12,16):
            cb=n*dy
            mult=(1+cb/65536)**.5*((1+base["rv32im"]/65536)*(1+base["thumbv6m"]/65536))**(-.25)
            test[n]={"dyadic_table_b":cb,"arbitrary_cut_table_b_same_literal_width":n*seg,
                     "ratio_size_factor_at_least":mult,"require_instruction_ratio_at_most_for_0.90":.90/mult}
        result[k]={"dyadic_leaf_lb":dy,"arbitrary_contiguous_pieces_lb":seg,
                   "byte_scenarios_full_replacement_no_old_code_added":test}
    result["mixed_cost_dyadic_table_only"]=sum(d["mixed_literal_payload_lb"] for d in cells.values())
    return result


def main():
    start=tools.stamp(); trace=[]
    with TemporaryDirectory(prefix=".rp-census-",dir=HERE) as td, ExitStack() as s:
        from pathlib import Path
        lib=oracle(Path(td)); s.callback(tools.release,lib)
        cells=enumerate_cuts(lib,trace)
    raw=b"".join(json.dumps(x,separators=(",",":")).encode()+b"\n" for x in trace)
    data=gzip.compress(raw,mtime=0)
    (HERE/"cuts.jsonl.gz").write_bytes(data)
    r={"start":start,"end":tools.stamp(),"seed":None,"platform":platform.platform(),
       "exponents":EXPS,"minimum_examined_node_words":MIN,"phase_step":MICRO,
       "lanes":LANES,"coefficients":"arbitrary real degree <=2 or <=3, one final integer RNE",
       "solver_sha256":SHA((HERE/"solver.py").read_bytes()),"script_sha256":SHA((HERE/"census.py").read_bytes()),
       "oracle_sha256":SHA((HERE/"oracle.c").read_bytes()),"template_sha256":tools.HASH["template.c"],
       "lower_bound":budget(cells),"witnesses":{"n":len(trace),"raw_sha256":SHA(raw),"gzip_sha256":SHA(data)},
       "duplicate_adjacent_cohort_cuts":0,
       "scope":"Sparse phases can only disprove. A feasible sample or unsearched small tile "
               "certifies no full-tile match. Count bounds exclude compressed/implicit coefficient "
               "generation and evaluating/double-rounding intermediate floors.",
       "cohorts":cells}
    (HERE/"census.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print(json.dumps(r["lower_bound"],indent=2))


if __name__=="__main__":
    main()
