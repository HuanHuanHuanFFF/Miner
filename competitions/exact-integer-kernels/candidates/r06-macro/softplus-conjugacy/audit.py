"""Independent Decimal exp enclosure, rounding cells, and same-word cost replay."""
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import lru_cache
import gzip
import json
import math
import os
import platform
import struct
import sys
from time import perf_counter

from interval import HERE, SIGN, digest, dump, stamp
from phase import FOOTPRINT, LN2, PHASE_RADIUS, RAD, U, history


def load(n):
    return json.loads((HERE/n).read_bytes())


def dy(w):
    return F(struct.unpack("<f",struct.pack("<I",w))[0])


@lru_cache(maxsize=65536)
def e(x):
    with localcontext(prec=135):
        t = Decimal(x.numerator)/Decimal(x.denominator)
        assert F(t)==x
        q = t.exp()
        return F(q.next_minus()),F(q.next_plus())


def H(x):
    return tuple(1+y for y in e(x))


def coeff_check(c, a, b):
    assert c-F(1,2) < a*U <= b*U < c+F(1,2)


def rounded_cell(w, a, b):
    assert 0 <= w <= 0x3f800000
    y = dy(w)
    hi = (y+dy(w+1))/2
    assert b<hi or (b==hi and not w&1)
    if w:
        lo = (y+dy(w-1))/2
        assert a>lo or (a==lo and not w&1)
    else:
        assert a>=0


def project(f, a, b):
    if f=="D":
        return 1/b,1/a
    k = 1 if f=="S" else 2
    return 1-k/a,1-k/b


def lattice_check(record):
    bins = record["counts_by_true_phase_binade"]
    spans = record["counts_by_complete_natural_slice"]
    total = Counter()
    for s in spans:
        a,b = (int(x,16) for x in s["common_z_half_open"])
        c = s["counts"]
        assert c["D:native:words"] == b-a
        assert c["D:reduced_Q24:gap"]==0
        for k,v in c.items():
            if not k.endswith("max_adjacent_output_jump"):
                total[k] += v
    for k in ("D:native","D:reduced_Q23","D:reduced_Q24"):
        for j in ("words","gap","nearest_wrong","reachable_but_nearest_wrong"):
            key = f"{k}:{j}"
            assert sum(x[key] for x in bins.values()) == total[key]
    assert total["D:native:words"]==181248
    with localcontext(prec=98):
        log2 = Decimal(2).ln()
        pmax = {p: int(log2*(1<<p)) for p in (22,23,24,29,30)}
    for tag,r in record["finite"].items():
        f = r["chart"]
        w = int(r["function_input"],16)
        z = dy(w & (SIGN-1))*(2 if f=="T" else 1)
        assert z==dy(int(r["common_z"],16))
        v = H(z)
        if "two_native_exp_inputs_in_decreasing_value_order" in r:
            a,b = (int(x,16)&(SIGN-1) for x in r["two_native_exp_inputs_in_decreasing_value_order"])
            assert b==a+1
            l,u = e(dy(a)),e(dy(b))
        else:
            n,k,p = r["left_phase_n_k_p"]
            assert 0<=k<=pmax[p]
            l = tuple((1<<n)*x for x in e(F(k,1<<p)))
            u = tuple((1<<n)*x for x in e(F(k+1,1<<p))) if k<pmax[p] else (F(2<<n),)*2
        assert l[1]<v[0]<=v[1]<u[0], tag
        if r["nearest_index"]:
            assert v[0]**2>l[1]*u[1]
        else:
            assert v[1]**2<l[0]*u[0]
        y = int(r["wanted"],16)
        endpoints = [int(x,16) for x in r["outputs_at_two_inputs"]]
        rounded_cell(y,*project(f,*v))
        for w,s in zip(endpoints,(l,u)):
            rounded_cell(w,*project(f,*s))
        assert min(endpoints)<=y<=max(endpoints)
        assert (y not in endpoints)==r["gap"]
        assert (y!=endpoints[r["nearest_index"]])==r["nearest_wrong"]
        assert abs(endpoints[0]-endpoints[1])==r["adjacent_output_rank_jump"]
    edges = record["exact_first_raw_range_edges_bracket"]
    bridge = [record["finite"][k] for k in record["first_gap_bridge_from_v_gt_one"]]
    first = int(edges["v_above_one"][1],16)
    assert [int(v["common_z"],16) for v in bridge] == list(range(first,first+len(bridge)))
    assert bridge[-1]["gap"] and not any(v["gap"] for v in bridge[:-1])
    for key,(a,b) in edges.items():
        x,y = (int(c,16) for c in (a,b))
        assert y==x+1
        zl,zr = dy(x),dy(y)
        l,r = H(zl),H(zr)
        if key.startswith("v_above"):
            i = 1 if key.endswith("one") else 8
            s,t = e(F(i))
            assert l[1]<s<=t<r[0]
        elif key=="v_native_lock_at_z":
            assert e(zl+F(1,1<<21))[1]<l[0]
            assert e(zr+F(1,1<<21))[0]>r[1]
        else:
            j = {"D_rounded_subnormal":(1<<23)-1,"D_at_most_2pow17_subnormal_ticks":1<<17,
                 "D_rounds_to_zero":0,"exp_at_negative_z_rounds_to_zero":0}[key]
            target = F(1<<150,2*j+1)
            if key.startswith("exp"):
                l,r = e(zl),e(zr)
            assert l[1]<target<r[0]
    # The full-range tanh input lattice cannot share the central Q30 contract.
    # For x=minsub, two consecutive Q148 points are r=0 (v=ln2) and r=2^-148.
    # Strict v between them follows from 0<v'(z)<1 and v(0)=ln2.
    small = dy(1)
    truth = project("T",*H(2*small))
    lo = (F(0),)*2
    hi = project("T",*(2*x for x in e(2*small)))
    for w,(a,b) in enumerate((lo,truth,hi)):
        rounded_cell(w,a,b)
    return {"census_totals_crosschecked":total,"independent_witnesses":len(record["finite"]),
            "independent_first_edges":len(edges),"first_native_gap_abs_word":bridge[-1]["common_z"],
            "full_range_tanh_reduced_Q148_hole":{"input":"00000001","wanted":"00000001",
               "two_outputs":["00000000","00000002"],"coarse_n":1,"lower_k":0}}


def table_check(receipt):
    tables = {}
    for fname,k in (("correction.u32le",256),("exp-suffix.u32le",128)):
        b = (HERE/fname).read_bytes()
        m = receipt["table_binding"][fname]
        assert len(b)==m["bytes"]==16*k and digest(b)==m["sha256"]
        table = list(struct.iter_unpack("<Iiii",b))
        for i,c in enumerate(table):
            if k==256:
                l,h = e(F(2*i+1,64))
                assert (e(F(2*c[0]-1,2*U))[1]-1)*h<1
                assert (e(F(2*c[0]+1,2*U))[0]-1)*l>1
                a,b = 1/(h+1),1/(l+1)
                coeff_check(c[1],-b/64,-a/64)
                coeff_check(c[2],(a-a*a)/8192,(b-b*b)/8192)
                s = (a+b)/2
                v = ((-2*s+3)*s-1)*s
                # |(-D+3D^2-2D^3)'| <= 1 for D in [0,.5].
                m = 6*64**3
                coeff_check(c[3],(v-b+a)/m,(v+b-a)/m)
            else:
                a,b = (1/t for t in reversed(e(F(2*i+1,256))))
                for j,v in enumerate(c):
                    scale = F((-1)**j,256**j*math.factorial(j))
                    coeff_check(v,*sorted((a*scale,b*scale)))
        tables[fname] = table
    assert e(F(4*LN2-1,4*U))[1]<2<e(F(4*LN2+1,4*U))[0]
    for item in receipt["proof_numeric_parts"]["coarse_windows"]:
        n = item["n"]
        a,b = (F(x,1<<23) for x in item["z_Q23_outward"])
        assert H(a)[0]> (1<<n)*e(F(1,512))[1]
        assert H(b)[1]< (1<<n)*e(F(511,512))[0]
    return tables


def scan(receipt,tables):
    result = {}
    counts = tuple({f:Counter() for f in ("D","S","T")} for _ in range(2))
    for i,(name,spec) in enumerate(receipt["trace_binding"].items()):
        g = (HERE/name).read_bytes()
        assert digest(g)==spec["gzip_sha256"]
        b = gzip.decompress(g)
        assert digest(b)==spec["ungzipped_sha256"]
        book = {}
        for line in b.splitlines():
            a = json.loads(line)
            f = a["chart"]
            w = int(a["raw_input"],16)
            y = int(a["exact"],16)
            fn = "tanh" if f=="T" else "sigmoid"
            z = dy(w&(SIGN-1))*(2 if f=="T" else 1)
            assert z==dy(int(a["common_z"],16))
            D = H(z)
            rounded_cell(y,*project(f,*D))
            c = counts[i][f]
            assert (fn,w) not in book
            book[fn,w] = a
            if i==0:
                x = z*32
                j = math.floor(x)
                assert 1<=j<256
                a0,a1,a2,a3 = tables["correction.u32le"][j]
                r = 2*(x-j)-1
                w3 = a2+math.floor(a3*r)
                w2 = a1+math.floor(w3*r)
                w1 = a0+math.floor(w2*r)
                n = max(1,math.floor(F(23,1<<27)*math.floor(z*(1<<23))))
                residue = (int(z*U)+w1-LN2*n) % U
                assert a["n"]==n and a["residual_q32"]==residue
                rL = (1<<n)*e(F(residue-PHASE_RADIUS,U))[0]
                rH = (1<<n)*e(F(residue+PHASE_RADIUS,U))[1]
                assert rL<=D[0]<=D[1]<=rH
                p,q = (int(x,16) for x in a["exp_input_envelope_projected_words"])
                rounded_cell(p,*project(f,rL,rL))
                rounded_cell(q,*project(f,rH,rH))
                c["attempts"]+=1
                assert a["gift_exact_exp"]==(p==q)
                c["gift_exact_exp_accepted"]+=a["gift_exact_exp"]
                rn = F(residue*128,U)
                j = math.floor(rn)
                r = 2*(rn-j)-1
                a0,a1,a2,a3 = tables["exp-suffix.u32le"][j]
                k = a0+math.floor((a1+math.floor((a2+math.floor(a3*r))*r))*r)
                assert k==a["exp_suffix_Fq32"]
                denom = U<<n
                kL,kH = F(k-RAD,denom),F(k+RAD,denom)
                assert kL<=1/D[1]<=1/D[0]<=kH
                yL,yH = (int(x,16) for x in a["suffix_envelope_projected_words"])
                if f=="D":
                    rounded_cell(yL,kL,kL)
                    rounded_cell(yH,kH,kH)
                else:
                    # Stored in increasing F order, not increasing projection.
                    mult = 1 if f=="S" else 2
                    rounded_cell(yL,1-mult*kL,1-mult*kL)
                    rounded_cell(yH,1-mult*kH,1-mult*kH)
                assert a["poly_exp"]==(yL==yH)
                c["poly_exp_accepted"]+=a["poly_exp"]
                assert a["coarse_n_outputs_overlap"]==(D[0]>1<<(n+1))
                c["coarse_n_outputs_overlap"]+=a["coarse_n_outputs_overlap"]
            else:
                s,t = e(z)
                a1,b1 = 1/t,1/s
                l = sum((-1)**j*a1**(j+1) for j in range(4))
                h = sum((-1)**j*b1**(j+1) for j in range(3))
                assert l<=1/D[1]<=1/D[0]<=h
                if f!="D":
                    m = 1 if f=="S" else 2
                    l,h = 1-m*h,1-m*l
                p,q = (int(x,16) for x in a["envelope"])
                rounded_cell(p,l,l)
                rounded_cell(q,h,h)
                assert a["certified"]==(p==q)
                c["non_saturated"]+=1
                c["third_order_with_exact_exp_accepted"]+=a["certified"]
        assert len(book)==spec["rows"]
        result[name] = book
    assert counts==(receipt["central_counts"],receipt["tail_counts"])
    return result


def prices(r,books):
    grid,weight,bind = history()
    assert bind==r["fixed_reference"]
    cost = r["budget"]
    p = FOOTPRINT.read_bytes()
    assert digest(p)==cost["footprint_receipt_sha256"]
    size = json.loads(p)["base_total_linked_bytes"]
    fact = math.prod((1+8192/65536)/(1+s/65536) for s in size.values())**.25
    q = {}
    for name,v in cost["scenarios"].items():
        tail = name.startswith("tail")
        book = books["tail-dev.jsonl.gz" if tail else "central-dev.jsonl.gz"]
        flag = (None if "all_hit" in name else "certified" if tail else
                "gift_exact_exp" if name=="central_gift_exact_exp" else "poly_exp")
        q[name] = []
        for val,key in ((0,"proxy_at_0"),(25,"proxy_at_25"),(37,"proxy_at_37_gift_free_suffix_and_projection")):
            ratios = []
            for (arch,fn),bag in grid.items():
                xs = []
                for w,(y,c) in bag.items():
                    a = book.get((fn,w))
                    if a is None:
                        m = c+v["outside_tax"]
                    else:
                        assert int(a["exact"],16)==y&(SIGN-1)
                        m = val if flag is None or a[flag] else c+val*v["uniform_attempt_charge_including_misses"]
                    xs.append((weight(w),c,m))
                for i,f in enumerate((.55,.30,.05)):
                    a = math.fsum(p[i]*c for p,c,m in xs)
                    b = math.fsum(p[i]*m for p,c,m in xs)
                    ratios.append((b/a)**(f/6))
            z = fact*math.prod(ratios)
            assert abs(z-v[key])<1e-12
            q[name].append(z)
    return q


def main():
    st = stamp()
    start = perf_counter()
    l,p = load("lattice.json"),load("phase.json")
    for m in (l,p):
        for fname,h in m["sources"].items():
            assert digest((HERE/fname).read_bytes())==h
    q = lattice_check(l)
    tables = table_check(p)
    books = scan(p,tables)
    price = prices(p,books)
    out = {"start":st,"end":stamp(),"seconds":perf_counter()-start,
           "source_sha256":digest((HERE/"audit.py").read_bytes()),
           "model_receipt_sha256":{n:digest((HERE/n).read_bytes()) for n in ("lattice.json","phase.json")},
           "old_contracts_sha256":{n:digest((HERE.parent/n/"README.md").read_bytes()) for n in
               ("output-anchor","native-round-side","radix-mobius")},
           "input_lattice":q,"coefficients_independently_enclosed":4*sum(map(len,tables.values())),
           "dev_rows_independently_replayed":{n:len(t) for n,t in books.items()},
           "independent_ratios_at_0_25_37":price,
           "environment":{"platform":platform.platform(),"cpu":os.getenv("PROCESSOR_IDENTIFIER"),"python":sys.version},
           "scope":"Independent Decimal-exp source and binary32 rounding cell verification of finite witnesses "
                   "and every development trace row. Full natural census counts reconciled, not rerun by Decimal."}
    dump("audit.json",out)
    print("audit",q["independent_witnesses"],"strict witnesses,",q["independent_first_edges"],"range edges,",
          len(books["central-dev.jsonl.gz"]), "central and",len(books["tail-dev.jsonl.gz"]),"tail dev rows")
    print("native totals", {k:v for k,v in q["census_totals_crosschecked"].items() if k.startswith("D:native")})


if __name__ == "__main__":
    main()
