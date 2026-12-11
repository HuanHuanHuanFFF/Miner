"""One fixed softplus correction and one common exp suffix; integer models only."""
from collections import Counter
from fractions import Fraction as F
import gzip
import importlib.util
import json
import math
import struct
from time import perf_counter

from interval import HERE, HI, LO, Q, L, SIGN, at_scale, cmp, digest, dump, exp
from interval import hx, output, parts, plus1, raw, rn, stamp, up

U = 1 << 32
MASK = U-1
LN2 = 0xb17217f8
PHASE_RADIUS = 10
SUFFIX_RADIUS = 6
RAD = PHASE_RADIUS + SUFFIX_RADIUS
PRE = ("mask_z", "raw_domain", "unpack_Q28", "corr_address_and_local",
       "corr_loads", "corr_horner", "coarse_n", "add_and_reduce")
# Literal optimistic RV-style operation ledger (not compiled instructions).
COST = dict(zip(PRE,(2,2,5,6,4,9,5,4)))
SUFFIX_COST = {"address_and_local":6,"loads":4,"horner":9}
PROJECT_COARSE_COST = {
    "shift_and_width":2,"half_add_and_rounded_rank":3,"remainder_and_guard":5,
    "subtract_raw_and_return":2}


def round_coeff(v):
    a,b = [round(x*U) for x in v]
    assert a == b
    return a


def logarithm_quantized(e, n, p):
    # Verify log(1+1/exp(z)), using only the same directed exp kernel.
    k = round(math.log1p(math.exp(-math.ldexp(n,-p)))*U)
    a,b = exp(2*k-1,33), exp(2*k+1,33)
    assert (a[1]-Q)*e[1] < Q*Q < (b[0]-Q)*e[0]
    return k


def make(get=exp):
    phase,suffix = [],[]
    for i in range(256):
        m = 2*i+1
        v = get(m,6)
        a,b = (F(Q,Q+e) for e in reversed(v))
        p0 = logarithm_quantized(v,m,6)
        p1 = round_coeff((-b/64,-a/64))
        g,h = a*(1-b), b*(1-a)
        p2 = round_coeff((g/(2*64**2),h/(2*64**2)))
        p3 = round_coeff((-h*(1-2*a)/(6*64**3),-g*(1-2*b)/(6*64**3)))
        phase.append((p0,p1,p2,p3))
    for i in range(128):
        a,b = (F(Q,e) for e in reversed(get(2*i+1,8)))
        co = []
        for j in range(4):
            w = F((-1)**j,256**j*math.factorial(j))
            co.append(round_coeff(sorted((a*w,b*w))))
        suffix.append(tuple(co))
    for f,s in ((phase,22),(suffix,24)):
        assert all(0<a<U and -(1<<31)<b<0<c<1<<31 and -(1<<31)<d<=0 for a,b,c,d in f)
        assert max(abs(row[3]) for row in f)*(1<<s) < 1<<31
    return phase,suffix


def prove_phase(phase,suffix,get=exp):
    assert cmp(get(4*LN2-1,34),(2*Q,)*2) < 0 < cmp(get(4*LN2+1,34),(2*Q,)*2)
    # coefficient and three integer floor errors, expressed in Q32 ticks
    phase_bound = 5+F(4,3)+F(11,4)
    suffix_bound = 5+F(1,24)
    assert phase_bound < PHASE_RADIUS and suffix_bound < SUFFIX_RADIUS
    vmin,vmax = get(1,9), get(511,9)
    windows = []
    for n in range(1,12):
        lo = (1<<18) if n == 1 else up(n*(1<<27),23)
        hi = min(8<<23,up((n+1)*(1<<27),23))
        assert cmp(plus1(get(lo,23)),tuple(a<<n for a in vmin))>0
        assert cmp(plus1(get(hi,23)),tuple(a<<n for a in vmax))<0
        windows.append({"n":n,"z_Q23_outward":[lo,hi]})
    return {"coarse_windows":windows,"R_strictly_between":["2^-9","1-2^-9"],
            "Q32_ln2_abs_error_ticks_lt":"1/4","phase_radius_ticks":PHASE_RADIUS,
            "suffix_radius_ticks":SUFFIX_RADIUS,"joint_radius_ticks":RAD,
            "fixed_forward_magnitude_ticks_bounds":[str(phase_bound),str(suffix_bound)],
            "peak_abs_coefficients":[[max(abs(t[j]) for t in g) for j in range(4)] for g in (phase,suffix)]}


def horner(a, r, s):
    k = a[3]
    for x in a[2::-1]:
        k = x + ((k*r) >> s)
    return k


def transform(w, phase):
    assert LO<=w<HI
    qz = at_scale(w,28)
    c = horner(phase[qz>>23], (qz & ((1<<23)-1))-(1<<22), 22)
    n = max(1, (23*(qz>>5)) >> 27)
    return n, ((qz<<4)+c-n*LN2)&MASK


def evaluate(Fq, n, f):
    denom = 1<<(32+n)
    return raw(Fq,denom) if f=="D" else raw(denom-(1 if f=="S" else 2)*Fq,denom)


def tail(w,f,get=exp):
    # Different dataflow: one common exp at -z, then two unrounded products.
    assert 0x40e00000<=w<0x43000000
    E = get(*parts(w))
    q,r = (F(Q,e) for e in reversed(E))
    assert r < F(1,1000)
    l,h = q-q*q+q**3-q**4, r-r*r+r**3
    if f!="D":
        j = 1 if f=="S" else 2
        l,h = 1-j*h,1-j*l
    return raw(l.numerator,l.denominator),raw(h.numerator,h.denominator)


FWD = HERE.parent/"shared-forward/forward.py"
FOOTPRINT = HERE.parent/"footprint-budget/result.json"


def history():
    spec = importlib.util.spec_from_file_location("softplus_frozen_helper", FWD)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    hb = helper.HISTORY.read_bytes()
    mb = helper.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    md = json.loads(mb)
    assert md["scope"] == "custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    assert digest(hb) == md["raw_sha256"] == helper.HASH["history"]
    bindings = {"helper":digest(FWD.read_bytes()),"fixed_dev_trace_gzip":digest(hb),
                "fixed_dev_metadata":digest(mb),"kit":md["kit"],
                "fixed_public_dev_commit":"c7c132f4513e9b87575578536242d787c9d26813"}
    return helper.history(),helper.weight,bindings


def diagnostics(data,phase,suffix,get=exp):
    diag = {}
    tc = {}
    central = {f:Counter() for f in ("D","S","T")}
    tails = {f:Counter() for f in ("D","S","T")}
    for fn in ("sigmoid","tanh"):
        for w,(ans,_) in data["rv32im",fn].items():
            assert ans == data["thumbv6m",fn][w][0]
            f = "T" if fn=="tanh" else "D" if w&SIGN else "S"
            mag = w & (SIGN-1)
            z = mag+(L if f=="T" else 0)
            Y = ans & (SIGN-1)
            if LO<=z<HI:
                n,v = transform(z,phase)
                assert PHASE_RADIUS<v<U-PHASE_RADIUS
                H = plus1(get(*parts(z)))
                d0 = get(v-PHASE_RADIUS,32)[0]<<n
                d1 = get(v+PHASE_RADIUS,32)[1]<<n
                assert d0<=H[0]<=H[1]<=d1
                assert output(f,H) == Y
                mid = horner(suffix[v>>25],(v&((1<<25)-1))-(1<<24),24)
                p = [evaluate(mid+d,n,f) for d in (-RAD,RAD)]
                d = [output(f,(a,a)) for a in (d0,d1)]
                g0 = d[0]==d[1]
                g1 = p[0]==p[1]
                assert not g0 or d[0]==Y
                assert not g1 or p[0]==Y
                assert min(d)<=Y<=max(d) and min(p)<=Y<=max(p)
                labels = ("attempts","gift_exact_exp_accepted","poly_exp_accepted","coarse_n_outputs_overlap")
                a = (True,g0,g1,H[0] >= Q<<(n+1))
                for k,b in zip(labels,a):
                    central[f][k] += b
                diag[fn,w] = {
                    "central":True,"chart":f,"raw_input":hx(w),"common_z":hx(z),"exact":hx(Y),
                    "n":n,"residual_q32":v,"exp_suffix_Fq32":mid,
                    "exp_input_envelope_projected_words":list(map(hx,d)),
                    "suffix_envelope_projected_words":list(map(hx,p)),
                    "gift_exact_exp":g0,"poly_exp":g1,"coarse_n_outputs_overlap":a[-1]}
            # Declared gift of free routing to non-saturated tail only. Saturated calls
            # don't count as a saving; lower-bound proxy does not charge for identifying them.
            if 0x40e00000<=z<0x43000000 and Y!=(0 if f=="D" else 0x3f800000):
                a,b = tail(z,f,get)
                assert a<=Y<=b and output(f,plus1(get(*parts(z))))==Y
                tails[f]["non_saturated"]+=1
                tails[f]["third_order_with_exact_exp_accepted"]+=a==b
                tc[fn,w] = {"chart":f,"raw_input":hx(w),"common_z":hx(z),
                           "tail":True,"exact":hx(Y),"certified":a==b,"envelope":list(map(hx,(a,b)))}
    return diag,tc,central,tails


def budget(data, weight, diag, tail_diag):
    meta = FOOTPRINT.read_bytes()
    prior = json.loads(meta)["base_total_linked_bytes"]
    sz = math.prod((65536+8192)/(65536+b) for b in prior.values())**.25
    scenarios = (("central_all_hit",None,True,2),
                 ("central_gift_exact_exp","gift_exact_exp",True,2),
                 ("central_both_cubics","poly_exp",True,2),
                 ("central_both_cubics_free_miss","poly_exp",False,2),
                 ("tail_non_saturated_all_hit_free_routing",None,False,0),
                 ("tail_alternating_with_exact_exp_free_routing","certified",False,0))
    out = {}
    for name,flag,paid,outside in scenarios:
        pools = []
        book = tail_diag if name.startswith("tail") else diag
        for (arch,fn),bag in data.items():
            for i,g in enumerate((.55,.30,.05)):
                old,kept,h,m = 0.,0.,0.,0.
                for w,(_,cost) in bag.items():
                    p = weight(w)[i]
                    old += p*cost
                    row = book.get((fn,w))
                    if row is None:
                        kept += p*(cost+outside)
                    elif flag is None or row[flag]:
                        h += p
                    else:
                        kept += p*cost
                        m += p
                pools.append((old,kept,h+(m if paid else 0),g/6))
        def value(q):
            return sz*math.prod(((k+q*a)/b)**g for b,k,a,g in pools)
        l,r = 0.,128.
        assert value(r)>.90
        for _ in range(42):
            m = (l+r)/2
            if value(m)<=.90:l=m
            else:r=m
        out[name] = {"proxy_at_0":value(0),"proxy_at_25":value(25),
                     "proxy_at_37_gift_free_suffix_and_projection":value(37),
                     "max_complete_path_for_0p90":l if value(0)<=.90 else None,
                     "uniform_attempt_charge_including_misses":paid,"outside_tax":outside}
    return {"footprint_receipt_sha256":digest(meta),"scenarios":out,
            "scope":"Whole-link 8 KiB each target, exp/Hard/tails factors held. Hits pay named total cost; "
                    "misses keep same-word #50, plus prescribed attempts; last fallback transfer gifted. "
                    "Tail gift also knows whether the answer is saturated, no routing tax there."}


def main():
    st = stamp()
    begin = perf_counter()
    phase,suffix = make()
    proof = prove_phase(phase,suffix)
    tables = {}
    for name,table in (("correction.u32le",phase),("exp-suffix.u32le",suffix)):
        b = b"".join(struct.pack("<Iiii",*x) for x in table)
        (HERE/name).write_bytes(b)
        tables[name] = {"bytes":len(b),"sha256":digest(b),"rows":len(table)}
    assert sum(v["bytes"] for v in tables.values())==6144
    data,weight,bind = history()
    diag,td,c,t = diagnostics(data,phase,suffix)
    assert len(diag)==2048
    traces = {}
    for name,m in (("central-dev.jsonl.gz",diag),("tail-dev.jsonl.gz",td)):
        b = "".join(json.dumps(v,separators=(",",":"))+"\n" for v in m.values()).encode("ascii")
        g = gzip.compress(b,mtime=0)
        (HERE/name).write_bytes(g)
        traces[name] = {"rows":len(m),"ungzipped_sha256":digest(b),"gzip_sha256":digest(g)}
    prices = budget(data,weight,diag,td)
    costs = {"activation_raw_to_residual_rv_style":COST,
             "adds_for_tanh_normal_double_before_bounds":1,
             "residual_to_F_rv_style":SUFFIX_COST,
             "coarse_chart_guard_round_pack_rv_style_excluding_dispatch":PROJECT_COARSE_COST,
             "minimum_arithmetic_total_for_this_list_S":sum(COST.values())+sum(SUFFIX_COST.values())+sum(PROJECT_COARSE_COST.values()),
             "scope":"Design operation list, not measured. Immediate/address constants in registers gifted; "
                     "M0+ exact two signed high products per Horner need decomposition. No claim of optimum or ISA bounds."}
    o = {"start":st,"end":stamp(),"seconds":perf_counter()-begin,
         "sources":{n:digest((HERE/n).read_bytes()) for n in ("interval.py","phase.py")},
         "proof_numeric_parts":proof,"table_binding":tables,"trace_binding":traces,
         "fixed_reference":bind,"central_counts":c,"tail_counts":t,"ledger":costs,"budget":prices}
    dump("phase.json",o)
    print("central",c,"tail",t)
    for k,v in prices["scenarios"].items():
        print(k,*[round(x,5) if isinstance(x,float) else x for x in v.values()])
    print("S schedule",costs["minimum_arithmetic_total_for_this_list_S"],"seconds",o["seconds"])


if __name__ == "__main__":
    main()
