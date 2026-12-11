"""Independent rational enclosure and ledger replay; no fit or new inputs."""
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import cache
import gzip
import json
import math
import re
import struct

from common import HERE, t, SHA, N, K, Q, S, M, LO, HI, checks
from host import read_chart


@cache
def independent_t(w):
    # Use exp(+2z) instead of exp(-2z), at a different precision.
    x = F((1<<23)+(w&0x7fffff))*F(2)**((w>>23)-150)
    with localcontext(prec=96):
        y = Decimal(2*x.numerator)/Decimal(x.denominator)
        assert F(y)==2*x
        a = y.exp()
        bs = [F(a.next_minus()),F(a.next_plus())]
    return tuple((z-1)/(z+1) for z in bs)


def chart(recs):
    table = (HERE/"chart.c").read_text(encoding="ascii")
    words = [int(x,16) for x in re.findall(r"0x([0-9a-f]{8})u",table)]
    assert words==[v for p in zip(*(r["words"] for r in recs)) for v in p]
    margins = []
    h = N//2
    for i,r in enumerate(recs):
        w = LO+i*N
        assert int(r["z_left"],16)==w
        left,right = independent_t(w)[0], independent_t(w+N)[1]
        if not r["words"][1]:
            assert r["words"]==[0,0,0]
            assert any(left<F(2)**e<right or 1-right<F(2)**e<1-left for e in range(-5,0))
            continue
        p_lo,tag,ctag = r["words"]
        eT,eD = r["eT"],r["eD"]
        e = -min(eT,eD)
        assert F(2)**eT<left<=right<F(2)**(eT+1)
        assert F(2)**eD<1-right<=1-left<F(2)**(eD+1)
        assert e==((tag>>23)&3)+2 and ((tag>>25)&1)==int(eT<eD)
        A,C,P0 = tag&((1<<23)-1),ctag>>17,((ctag&((1<<17)-1))<<32)|p_lo
        assert [P0,A,C]==[r[f] for f in ("P0","A","C")]
        H = 1<<(23+e)
        dx = F(2)**((w>>23)-150)
        a,b = independent_t(w+h)
        a1,b1 = 1-b*b,1-a*a
        terms = ((P0,a*H*Q,b*H*Q),(A,a1*H*dx*Q,b1*H*dx*Q),
                 (C,a*a1*H*dx*dx*Q*S,b*b1*H*dx*dx*Q*S))
        assert all(n-F(1,2)<a<=b<n+F(1,2) for n,a,b in terms)
        zz = [left*left,right*right]
        if zz[0]<F(2,3)<zz[1]:
            zz.append(F(2,3))
        rem = max(abs(2*(1-u)*(3*u-1)) for u in zz)*(h*dx)**3*H*Q/6
        qa = F(1+h,2)+F(h*h,2*S)+h
        E = (tag>>26)<<14
        assert E==r["error_strict_ticks"] and rem+qa<E<Q//2
        assert h*max(A>>6,C)<1<<31 and P0//Q>math.ceil(F((A>>6)*h,Q//64))
        # h floor remainders in P-Q*g_f are nonnegative. The quadratic
        # term is nonpositive on BOTH sides of the row center.
        lo = P0%Q-(A%64)*h-h*math.ceil(F(C*h,S))
        hi = P0%Q+(A%64)*h+Q-64
        wide = max(abs(lo),abs(hi)) + (Q<<e)-Q + (Q<<e)//2 + E
        assert wide<=r["centered_lift_bound_ticks"]<M//2
        margins.append(M//2-wide)
    assert len(margins)==763
    return words,min(margins)


def gz_rows(name, bind):
    g = (HERE/name).read_bytes()
    assert SHA(g)==bind["gzip_sha256"]
    r = gzip.decompress(g)
    assert SHA(r)==bind["raw_sha256"]
    lines = r.splitlines()
    assert len(lines)==bind["rows"]
    return map(json.loads,lines)


def traces(host, targets):
    model,exact = {},{}
    for key,*values in gz_rows("host-rows.jsonl.gz", host["trace"]):
        if key=="model":
            j,*row = values
            assert j not in model and len(row)==14 and all(sum(row[i:i+3])==N for i in range(0,12,3))
            model[j]=row
        else:
            j,lane,*row,w = values
            assert key=="exact" and (j,lane) not in exact and 0<=lane<4
            exact[j,lane]=row
            assert len(row)==4 and bool(row[3])==bool(w)
    assert set(model)==set(range((HI-LO)//N))
    h = host["selected_full_rows_exact_c"]
    s = h["plan_rows"]
    assert len(exact)==len(s)*4 and h["calls"]==len(exact)*N
    assert max(v[12] for v in model.values())==62
    assert max(v[13] for v in model.values())==host["whole_route_integer_model"]["max_observed_centered_distance_ticks"]
    for k in range(4):
        a = [sum(r[i+3*k] for r in model.values()) for i in range(3)]
        b = [sum(exact[j,k][i] for j in s) for i in range(4)]
        assert a==host["whole_route_integer_model"]["full_counts_seam_uncertain_accepted"][k]
        assert b==h["counts_seam_uncertain_accepted_unguarded_mismatches_per_lane"][k]
        assert all(exact[j,k][:3]==model[j][3*k:3*k+3] for j in s)
    cur = {}
    pair = Counter()
    bins = defaultdict(Counter)
    for arch,fn,w,kind,y,n,c in gz_rows("target-words.jsonl.gz", targets["trace"]):
        k = (arch,fn,w)
        assert k not in cur
        cur[k]=kind,y
        tag = "-" if int(w,16)>>31 else "+"
        bins[arch,fn,kind+tag][str(n)]+=1
        if c is not None and kind!="outside":
            pair["domain"]+=1
            if kind=="hit":
                pair["hit"]+=1
                pair["faster"]+=n<c
    assert all(cur["thumbv6m" if a=="rv32im" else "rv32im",f,w]==v for (a,f,w),v in cur.items())
    for a,v in targets["targets"].items():
        assert SHA((HERE/f"target-{a}.s").read_bytes())==v["asm_sha256"]
        for f,x in v["retirement_from_raw_instruction_entry_until_probe_return"].items():
            assert all(bins[a,f,k]==v["hist"] for k,v in x.items())
    assert pair["faster"]==0 and pair["hit"]==sum(x["hit_words"] for x in targets["paired_domain"].values())
    assert pair["domain"]==sum(x["domain_words"] for x in targets["paired_domain"].values())
    return dict(pair)


def main():
    ts = t.stamp()
    checks()
    r,sha = read_chart()
    h,z = [(HERE/f"{a}.json").read_bytes() for a in ("host","target")]
    v,w = json.loads(h),json.loads(z)
    assert v["chart_sha256"]==w["chart_sha256"]==sha
    for f,x in v["sources_sha256"].items():
        assert SHA((HERE/f).read_bytes())==x
    assert SHA((HERE/"target.py").read_bytes())==w["target_driver_sha256"]
    table, margin = chart(r["chart"])
    assert SHA(struct.pack(f"<{len(table)}I",*table))==r["row_packet_le_sha256"]
    p = v["constant_offset_lift_counterexample"]
    ws = p["words"]
    e = r["chart"][0]["eT"]
    for x in ws:
        z0 = int(x["input"],16)
        yy = [((126+e)<<23)+round(a*(1<<(23-e))) for a in independent_t(z0)]
        assert yy==[int(x["exact_c"],16)]*2
        assert x["exact_c"]==x["actual_c"]
    span = abs(int(ws[1]["exact_c"],16)-int(ws[0]["exact_c"],16))
    assert span==p["exact_raw_word_span"]>=ws[0]["rank_period"]==ws[1]["rank_period"]
    sums = traces(v,w)
    out = {"start":ts,"end":t.stamp(),"sources_sha256":SHA((HERE/"audit.py").read_bytes()),
           "chart_sha256":sha,"host_sha256":SHA(h),"target_sha256":SHA(z),
           "active_charts_independent_analytic_certificate":r["active_rows"],
           "min_centered_headroom_ticks_independent_bound":margin,"constant_anchor_exact_c_span":span,
           "host_ledger_rows":v["trace"]["rows"],"target_trace_rows":w["trace"]["rows"],"paired":sums}
    (HERE/"audit.json").write_bytes((json.dumps(out,indent=2)+"\n").encode("ascii"))
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
