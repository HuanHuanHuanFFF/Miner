"""Replay frozen evidence with unbounded integers and a separate O2 exact-c."""
from collections import Counter, defaultdict
from contextlib import ExitStack
from fractions import Fraction as F
import gzip
from itertools import combinations, product
import json
import math
from pathlib import Path
from random import Random
import struct
from tempfile import TemporaryDirectory

from common import HERE, PREV, LANES, SHA, t, I, U, hx, hull

SIGN = 1 << 31
WRAP = 1 << 32
OLD = (("old_quadratic_cut", 4, 0x40661000, 4096),
       ("old_cubic_cut", 1, 0x40828000, 32768))
CASES = OLD + tuple((f"regular_{j}_{e}", j, ((e+127)<<23)|0x150000, 8192)
                    for e in (-1, 0, 1) for j in range(5))
SYNTHETIC_TEST_SEED = 0x6C105ED


def file(name):
    return (HERE / name).read_bytes()


def trace_rows(name, binding):
    gz = file(name)
    assert SHA(gz) == binding["gzip_sha256"]
    raw = gzip.decompress(gz)
    assert SHA(raw) == binding["raw_sha256"]
    lines = raw.splitlines()
    assert len(lines) == binding["rows"]
    return map(json.loads, lines)


def strip(r, q, lo, hi, i):
    return -((hi-q*r[i])//i), (q*(r[i]+1)-lo-1)//i+1


def witness(lohi, kind, ix):
    if kind == 0:
        assert len(ix) == 1
        lo, hi = lohi(ix[0])
        assert lo >= hi
    else:
        assert kind == 1 and len(ix) == 4
        i,j,x,y = ix
        assert i < j and x < y
        lo = lohi(j)[0]-lohi(i)[1]
        hi = lohi(y)[1]-lohi(x)[0]
        assert lo*(y-x) >= hi*(j-i)


def brute_hull(box):
    """Small synthetic stress only: all pairs, not the C hull algorithm."""
    rng = Random(SYNTHETIC_TEST_SEED)
    tests = Counter()
    out = (I*8)()

    def verify(lohi, pts, kind):
        assert kind in (0,1,2)
        lo = max(F(lohi(j)[0]-lohi(i)[1],j-i) for i,j in combinations(pts,2))
        hi = min(F(lohi(j)[1]-lohi(i)[0],j-i) for i,j in combinations(pts,2))
        feas = lo < hi and all(lohi(j)[0] < lohi(j)[1] for j in pts)
        assert (kind == 2) == feas
        if feas:
            assert lo == F(out[0],out[1]) and hi == F(out[2],out[3])
        else:
            witness(lohi, kind, list(out)[:1 if kind==0 else 4])

    def given(pts):
        n = len(pts)
        lo, hi = zip(*pts)
        verify(pts.__getitem__, range(n), box.given_box(n,(I*n)(*lo),(I*n)(*hi),out))
        tests["given_box"] += 1

    for pts in product(((-2,1),(-1,0),(0,1),(1,2),(0,3),(1,1)), repeat=3):
        given(pts)
    for j in range(512):
        n = 3+rng.randrange(30)
        slope, base = rng.randrange(-30,31), rng.randrange(-40,41)
        lines = [base+slope*i+rng.randrange(-5,6) for i in range(n)]
        given(tuple((a,a+rng.randrange(1,12)) for a in lines))
        q = 1<<rng.randrange(1,10)
        lo = rng.randrange(q)
        hi = rng.randrange(lo,q)
        p = rng.randrange(lo,hi+1)
        r = [0]
        for i in range(1,n):
            if j%2:
                r.append((p+i*(500+(55*i+7)//32))//q)
            else:
                r.append(r[-1]+rng.randrange(6))
        k = box.staircase_box(n,(U*n)(*r),q,lo,hi,out)
        verify(lambda i:strip(r,q,lo,hi,i), range(1,n), k)
        tests["staircase_box"] += 1
    return dict(tests)


def nested(row, r, cuts):
    n, k = len(r), row["outer_k"]
    Q = 1<<k
    assert (r[-1]+1)*Q <= WRAP < (r[-1]+1)*Q*2
    z = row["nested"]
    assert z["cuts"] == len(cuts)
    end = covered = 0
    for lo,hi,kind,ix in sorted(cuts):
        assert end<=lo<=hi<Q and all(1<=x<n for x in ix)
        witness(lambda i:strip(r,Q,lo,hi,i),kind,ix)
        covered += hi-lo+1
        end = hi+1
    if z["status"] == "excluded_even_real_inner":
        assert covered==Q==z["phase_points_proven_impossible"]
        assert z["phase_points_unexamined"]==z["real_singletons_not_materialized"]==0
        return Q
    assert z["status"]=="integer_exact"
    a,c,d,s,p = (z["coef"][key] for key in ("A","C","D","s","p"))
    assert 0<=p<Q and 0<=s<32 and -(1<<31)<=c<(1<<31) and 0<=d<(1<<s)
    assert not any(lo<=p<=hi for lo,hi,*_ in cuts)
    vs = [c*i+d for i in range(n)]
    assert z["coef"]["inner_min_max"]==[min(vs),max(vs)]
    assert -(1<<31)<=min(vs)<=max(vs)<1<<31
    ws = [i*(a+v//(1<<s)) for i,v in enumerate(vs)]
    assert all((w+p)//Q==y for w,y in zip(ws,r))
    assert 0<=min(ws)+p<=max(ws)+p==z["coef"]["outer_max"]<WRAP
    p0,p1 = z["coef"]["phase_window_exact"]
    assert max(0,max(Q*y-w for w,y in zip(ws,r)))<=p0<=p<=p1
    assert p1<=min(Q-1,min(Q*(y+1)-1-w for w,y in zip(ws,r)))
    return None  # partial vetoes do not establish phase-set exhaustiveness


def integrated(row, r):
    z = row["integrated"]
    s, b = z["s"], z["b"]
    assert s==max(5,(len(r).bit_length()-1)-6) and b==1<<(s-1)
    # Independent prefix integration of the staircase: G(t+1)-G(t)=q(t).
    g = [0]
    for i in range(len(r)-1):
        g.append(g[-1]+((i+b)//(1<<s)))
    if z["status"]=="impossible_free_C":
        x,y,f,w = z["witness"]
        assert y==[r[i] for i in x] and f==[g[i] for i in x]
        assert not any((sum(w),sum(a*i for a,i in zip(w,x)),sum(a*v for a,v in zip(w,f))))
        assert F(abs(sum(a*v for a,v in zip(w,y))),sum(map(abs,w)))==F(z["radius"])>F(1,2)
    else:
        assert z["status"]=="feature_exact"
        co = [F(x) for x in z["affine_coeff"]]
        D = math.lcm(*(x.denominator for x in co))
        a,b,c = (int(x*D) for x in co)
        err = max(abs(D*y-a-b*i-c*G) for i,(y,G) in enumerate(zip(r,g)))
        assert F(err,D)==F(z["radius"])<F(1,2)
        assert z["materialization"]=="dyadic_amplitude_excluded"
        Q = 1<<row["outer_k"]
        L = [Q*y-z["fixed_amplitude"]*v for y,v in zip(r,g)]
        witness(lambda i:(L[i],L[i]+Q),1,z["cut"])
    return g


def amplitude_certificate(x, r, g, Q):
    cand = []
    # Same four frozen word offsets as the old polynomial contradiction.
    # Two triple contrasts cancel free slope and intercept, not G.
    for i,j,k in (x[:3],x[1:]):
        ix = (i,j,k)
        w = (k-j,i-k,j-i)
        h = sum(a*g[b] for a,b in zip(w,ix))
        v = sum(a*r[b] for a,b in zip(w,ix))
        assert sum(w)==sum(a*b for a,b in zip(w,ix))==0 and h>0
        lo,hi = F(Q*(v-(k-i)),h), F(Q*(v+(k-i)),h)
        cand.append({"offsets":ix,"weights":w,"delta_G":h,"delta_rank":v,
                     "bound":[str(lo),str(hi)]})
    lo = max(F(z["bound"][0]) for z in cand)
    hi = min(F(z["bound"][1]) for z in cand)
    assert -16<lo<hi<-8 and math.ceil(lo)>math.floor(hi)
    return {"normalization_outer_k":Q.bit_length()-1,"closed_band":[str(lo),str(hi)],
            "bound_witnesses":cand,"integer_count_inside":0}


def audit_isa(receipt, expected):
    count = defaultdict(Counter)
    seen = defaultdict(set)
    for arch,n,x,y,k in trace_rows("target-trace.jsonl.gz",receipt["trace"]):
        assert arch in t.ARCH and n in expected and k>0
        w = int(x,16)
        m = expected[n].get(w)
        assert int(y,16)==(0 if m is None else m) and w not in seen[arch,n]
        seen[arch,n].add(w)
        count[arch,n,"reject" if m is None else "body"][str(k)] += 1
    for arch,d in receipt["targets"].items():
        assert SHA(file(f"layout-{arch}.s"))==d["assembly_sha256"]
        assert d["sizes"][".rodata"]==6*20
        for n,z in d["paths"].items():
            assert set(expected[n])<=seen[arch,n]
            for path in ("body","reject"):
                h = count[arch,n,path]
                assert h==z[path]["hist"] and sum(h.values())==z[path]["n"]
    return sum(map(len,seen.values()))


def main():
    start = t.stamp()
    source, compiled = file("search.json"), file("layout.json")
    s, rec = json.loads(source), json.loads(compiled)
    prior = (PREV/"audit.json").read_bytes()
    old = json.loads(prior)["one_differentiating_counterexample_per_degree"]
    assert SHA(source)==rec["search_receipt_sha256"]
    for name in ("eik.h","template.c"):
        assert SHA((t.RUNTIME/name).read_bytes())==t.HASH[name]
    for name,sha in s["sources"].items():
        assert SHA(file(name))==sha
    for name,key in (("probe.c","probe_c"),("bank-data.c","bank_data_c"),("layout.py","emitter")):
        assert SHA(file(name))==rec["sources"][key+"_sha256"]
    boxes = defaultdict(list)
    for j,*cut in trace_rows("phase-veto.jsonl.gz",s["veto"]):
        assert 0<=j<len(CASES)
        boxes[j].append(cut)
    assert len(s["rows"])==len(CASES)
    oldproof, eliminated, expected = {}, {}, {}
    matches = nested_pass_inputs = calls = 0
    with TemporaryDirectory(prefix=".st-audit-",dir=HERE) as tmp, ExitStack() as stack:
        work = Path(tmp)
        exact = t.compile_dll(work,t.RUNTIME/"template.c","exact")
        stack.callback(t.release,exact)
        box = hull(work)
        stack.callback(t.release,box)
        small = brute_hull(box)
        refs = [t.unary(exact,"eik_"+f) for f in ("sigmoid","sigmoid","tanh","exp","exp")]
        for j,(row,(tag,lane,m,n)) in enumerate(zip(s["rows"],CASES)):
            assert (row["index"],row["id"],row["lane_number"],row["lane"],
                    row["raw_magnitude_base"],row["n"]) == (j,tag,lane,LANES[lane],hx(m),n)
            orient = -1 if lane in (1,4) else 1
            w0 = m|(SIGN if orient<0 else 0)
            y = [refs[lane](w0+i) for i in range(n)]
            calls += n
            r = [orient*(v-y[0]) for v in y]
            assert y[0]==int(row["word0"],16) and r[-1]==row["span"] and sorted(r)==r
            assert SHA(struct.pack(f"<{n}I",*y))==row["exact_c_little_endian_words_sha256"]
            z = nested(row,r,boxes[j])
            if z is not None:
                eliminated[tag] = z
            else:
                f = "sigmoid" if lane==0 else "tanh"
                assert lane in (0,2)
                support = {w0+i:v for i,v in enumerate(y)}
                if lane==2:
                    for i,v in enumerate(y):
                        w = (w0+i)|SIGN
                        support[w] = refs[lane](w)
                        assert support[w]==v|SIGN
                    calls += n
                expected["flat_"+f] = expected["bank_"+f] = support
                nested_pass_inputs += n
            g = integrated(row,r)
            matches += n
            if j in (0,1):
                deg = j+2
                cut = old[str(deg)]
                assert (cut["lane"],cut["node_start_raw"],cut["n"])==(LANES[lane],hx(m),n)
                assert all(v>>23==y[0]>>23 for v in y)
                x,w = cut["unequal_points"],cut["terminal_integer_weights"]
                assert all(sum(a*i**k for a,i in zip(w,x))==0 for k in range(deg+1))
                assert cut["unequal_ranks"]==[y[i] for i in x]
                rad = F(abs(sum(a*y[i] for a,i in zip(w,x))),sum(map(abs,w)))
                assert rad==F(cut["unequal_rational_radius_lower"])>F(1,2)
                oldproof[str(deg)]=str(rad)
            if j==0:
                p = rec["exact_integral_fixed_row"]
                band = amplitude_certificate(x,r,g,1<<row["outer_k"])
                A,B,C = (p[name] for name in ("rounded_A_with_bias","slope_fraction_B","opt_C_magnitude"))
                assert all(p["integer_slope"]*i+(A+B*i-C*v)//WRAP==q for i,(q,v) in enumerate(zip(r,g)))
                cheap = [p["offset_p"]+p["integer_linear"]*i+p["cheap_amp"]*v for i,v in enumerate(g)]
                assert 0<=min(cheap)<=max(cheap)<WRAP
                yp = [y[0]-(v>>p["k"]) for v in cheap]
                diff = [[hx(w0+i),hx(v),hx(q)] for i,(v,q) in enumerate(zip(yp,y)) if v!=q]
                assert len(diff)==rec["actual_c_Host"]["integral_2mul_unsafe"]["mismatch"]
                assert diff[0]==rec["actual_c_Host"]["integral_2mul_unsafe"]["first"]
                expected["integral_exact"] = {w0+i:v for i,v in enumerate(y)}
                expected["integral_2mul_unsafe"] = {w0+i:v for i,v in enumerate(yp)}
    assert set(expected)==set(rec["actual_c_Host"])
    assert all(len(expected[n])==d["n"] for n,d in rec["actual_c_Host"].items())
    trace = audit_isa(rec,expected)
    out = {"start":start,"end":t.stamp(),"search_sha256":SHA(source),"layout_sha256":SHA(compiled),
           "old_round_polytope_audit_sha256":SHA(prior),"driver_sha256":SHA(file("audit.py")),
           "full_projection_tiles":len(CASES),"full_projection_words_O2_exact_c":matches,
           "O2_exact_c_calls_including_negative_tanh":calls,
           "nested_integer_formula_words":nested_pass_inputs,
           "veto_replayed":sum(map(len,boxes.values())),"all_phase_points_rejected_by_tile":eliminated,
           "old_polynomial_veto_radius":oldproof,"exp_integral_amplitude_certificate":band,
           "exp_cheap_unsigned_numerator_bounds":[min(cheap),max(cheap)],
           "exp_cheap_mismatch_count":len(diff),"exp_cheap_first_mismatch":diff[0],
           "all_machine_trace_rows_replayed":trace,
           "small_hull_all_pairs_comparisons":{"synthetic_seed":SYNTHETIC_TEST_SEED,**small}}
    (HERE/"audit.json").write_bytes((json.dumps(out,indent=2)+"\n").encode("ascii"))
    print(json.dumps(out,indent=2))


if __name__ == "__main__":
    main()
