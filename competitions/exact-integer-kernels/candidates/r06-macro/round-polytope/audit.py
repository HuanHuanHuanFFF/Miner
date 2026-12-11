"""Independent raw exact-c/witness replay; shape restrictions are intentional."""
from collections import Counter
from contextlib import ExitStack
from fractions import Fraction as F
from functools import cache
import gzip
import json
import math
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

from common import HERE, LANES, tools, cohort_base, SHA, W
from solver import annihilator, verify_cut


def main():
    start=tools.stamp()
    r=json.loads((HERE/"census.json").read_bytes())
    raw=(HERE/"cuts.jsonl.gz").read_bytes()
    assert SHA(raw)==r["witnesses"]["gzip_sha256"]
    dec=gzip.decompress(raw)
    assert SHA(dec)==r["witnesses"]["raw_sha256"]
    rows=list(map(json.loads,dec.splitlines()))
    assert len(rows)==r["witnesses"]["n"]
    for f in ("eik.h","template.c"):
        assert SHA((tools.RUNTIME/f).read_bytes())==tools.HASH[f]
    index={}
    hist=Counter()
    docs={}
    tile_digests={}
    raw_tiles=(HERE/"tiles.json").read_bytes()
    tiles=json.loads(raw_tiles)
    with TemporaryDirectory(prefix=".rp-audit-",dir=HERE) as td, ExitStack() as s:
        path=Path(td)
        exact=tools.compile_dll(path,tools.RUNTIME/"template.c","exact")
        s.callback(tools.release,exact)
        ref=[tools.unary(exact,f"eik_{x}") for x in ("sigmoid","sigmoid","tanh","exp","exp")]
        @cache
        def y(k,e,t):
            w=cohort_base(e)+t
            if k in (1,4):w|=1<<31
            return ref[k](w)
        for nth,(d,k,e,a,n,xx,yy,ww) in enumerate(rows):
            assert d in (2,3) and 0<=k<len(LANES) and e in r["exponents"]
            assert n&(n-1)==0 and 0<=a<=W-n and a%n==0
            assert all(x0<x1 for x0,x1 in zip(xx,xx[1:])) and 0<=xx[0]<=xx[-1]<n
            triplet=(d,k,e,a,n)
            assert triplet not in index,index.get(triplet)
            index[triplet]=nth
            assert yy==[y(k,e,a+x) for x in xx]
            verify_cut((xx,yy,ww),d)
            hist[d]+=1
        for d in (2,3):
            # One localized discriminator, not another full finite-difference
            # scan. The reference shape is the old one equal stride test.
            for nth in sorted(range(len(rows)),key=lambda j:(rows[j][4],abs(rows[j][2]),j)):
                dp,k,e,a,n,x,v,w=rows[nth]
                if dp!=d: continue
                # Prefer a genuine polynomial/phase conflict, not just a
                # fold at an output exponent transition. Endpoint exponents
                # suffice here by monotonicity of each exact output lane.
                if (y(k,e,a)>>23)!=(y(k,e,a+n-1)>>23):continue
                tt=tuple(j*((n-1)//(d+1)) for j in range(d+2))
                zz=[y(k,e,a+xj) for xj in tt]
                ell=annihilator(tt)
                ratio=F(abs(sum(nu*c for nu,c in zip(ell,zz))),sum(map(abs,ell)))
                if ratio<=F(1,2):
                    dr,sr=verify_cut((x,v,w),d)
                    docs[str(d)]={"lane":LANES[k],"input_e":e,
                                  "node_start_raw":f"{cohort_base(e)+a:08x}","n":n,
                                  "unequal_witness_id":nth,"unequal_points":x,"unequal_ranks":v,
                                  "terminal_integer_weights":w,"unequal_rational_radius_lower":str(F(dr,sr)),
                                  "legacy_equal_test_offsets":tt,"legacy_equal_lower":str(ratio),
                                  "stays_in_one_output_binade":True}
                    break
        assert len(docs)==2
        replays=y.cache_info().misses
        # O3's official-template warning is not inherited by the O2 oracle.
        # Recheck all positive-proof raw output sequences independently, too.
        n_words=tiles["settings"]["N"]
        for variant in tiles["variants"].values():
            for row in variant["solves"]:
                lane=LANES.index(row["key"][0])
                base=int(row["base"],16)
                key=lane,base
                if key not in tile_digests:
                    w0=base|((1<<31) if lane in (1,4) else 0)
                    values=[ref[lane](w0+j) for j in range(n_words)]
                    tile_digests[key]=SHA(struct.pack(f"<{n_words}I",*values))
                assert tile_digests[key]==row["independent_exact_c_le_sha256"]
    dy_total=Counter()
    arb_total=Counter()
    mixed_cost=0
    for k,name in enumerate(LANES):
        for e in r["exponents"]:
            group=r["cohorts"][f"{name}/{e}"]
            for d in (2,3):
                stack=[(0,W)]
                cuts=[]
                while stack:
                    a,n=stack.pop()
                    key=(d,k,e,a,n)
                    if key not in index: continue
                    j=index[key]
                    x=rows[j][5]
                    cuts.append((a+x[0]+1,a+x[-1],j))
                    if n//2>=r["minimum_examined_node_words"]:
                        stack.extend(((a,n//2),(a+n//2,n//2)))
                assert len(cuts)+1==group[str(d)]["dyadic_leaves_lb"]
                dy_total[str(d)]+=len(cuts)+1
                upto=-1
                pick=[]
                for l,h,j in sorted(cuts,key=lambda z:(z[1],z[0],z[2])):
                    if upto<l:
                        pick.append(j)
                        upto=h
                assert pick==group[str(d)]["disjoint_witness_ids"]
                arb_total[str(d)]+=len(pick)
            def mixed(a,n):
                if (3,k,e,a,n) in index:
                    if n//2>=r["minimum_examined_node_words"]:
                        return mixed(a,n//2)+mixed(a+n//2,n//2)
                    return 24
                return 16 if (2,k,e,a,n) in index else 12
            mix=mixed(0,W)
            assert mix==group["mixed_literal_payload_lb"]
            mixed_cost+=mix
    out={"start":start,"end":tools.stamp(),"whole_witness_replay_count":dict(hist),
         "O2_separately_compiled_exact_c_unique_calls":replays,
         "witnesses_gzip_sha256":SHA(raw),"census_sha256":SHA((HERE/"census.json").read_bytes()),
         "tiles_sha256":SHA(raw_tiles),"O2_distinct_full_rank_tile_hashes":len(tile_digests),
         "O2_full_rank_inputs_nonduplicated":len(tile_digests)*n_words,
         "driver_sha256":SHA((HERE/"audit.py").read_bytes()),
         "template_sha256":tools.HASH["template.c"],
         "independent_census_counts":{
             "dyadic":dict(dy_total),"arbitrary_contiguous_pieces":{k:n+len(LANES) for k,n in arb_total.items()},
             "literal_12_16_mixed_dyadic":mixed_cost},
         "one_differentiating_counterexample_per_degree":docs}
    (HERE/"audit.json").write_bytes((json.dumps(out,indent=2)+"\n").encode("ascii"))
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
