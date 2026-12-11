"""Run the exhaustive decoded-wide check and fixed exact-c complete rows."""
from contextlib import ExitStack
import ctypes as ct
from fractions import Fraction as F
import gzip
import json
import os
from pathlib import Path
import platform
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from common import (HERE,t,SHA,hx,N,K,Q,S,LO,HI,SIGN,SIG_OFF,ROWS,LANES,FN,checks,cc)
from synth import t_box

U = ct.c_uint32
PTR = ct.POINTER(U)
BASE_FLAGS = ("-std=c11","-O2","-ffreestanding","-fno-builtin")
UB = ("-Wall","-Wextra","-Werror","-pedantic-errors",
      "-fsanitize=undefined","-fsanitize-undefined-trap-on-error")


def read_chart():
    b = (HERE/"chart.json").read_bytes()
    ch = json.loads(b)
    for f,z in (ch["source_sha256"]|ch["generated_sha256"]).items():
        assert SHA((HERE/f).read_bytes())==z,f
    assert ch["rows"]==ROWS and ch["words_per_row"]==N and ch["k"]==K
    return ch,SHA(b)


def build(work, exact=False):
    dll = work/("probe.dll" if os.name=="nt" else "probe.so")
    position = () if os.name=="nt" else ("-fPIC",)
    sources = [HERE/"probe.c",HERE/"chart.c"]
    if exact:
        checks()
        obj = work/"fixed-exact.o"
        cc(work,BASE_FLAGS+position+("-c","-include",str(t.RUNTIME/"eik.h")),
           (t.RUNTIME/"template.c",),obj)
        sources.extend((HERE/"unguarded.c",HERE/"verify.c",obj))
    cc(work,BASE_FLAGS+UB+position+("-shared",),sources,dll,
       ("-static-libgcc",) if os.name=="nt" else ())
    return ct.CDLL(str(dll))


def analytic_witness(r, lane, witness):
    # Recompute the directed word with a Decimal-to-rational enclosure, not
    # the fitted Taylor center or the 64-bit integer model used in the sweep.
    w,guess,want = [int(x,16) for x in witness]
    z = (w&(SIGN-1))-(SIG_OFF if lane<2 else 0)
    l,h = t_box(z)
    if lane == 0:
        v = [0x3f000000+round(x*(1<<23)) for x in (l,h)]
        midpoint_coordinate = [l*(1<<23),h*(1<<23)]
    elif lane == 1:
        e = r["eD"]
        y = [(1-x)*(1<<(23-e)) for x in (h,l)]
        v = [((125+e)<<23)+round(v) for v in y]
        midpoint_coordinate = y
    else:
        e = r["eT"]
        y = [x*(1<<(23-e)) for x in (l,h)]
        v = [(((126+e)<<23)+round(x))|(w&SIGN) for x in y]
        midpoint_coordinate = y
    assert all(x==want for x in v) and guess!=want
    return {"input":hx(w),"unguarded":hx(guess),"exact_c":hx(want),
            "directed_pre_round_coordinate":list(map(str,midpoint_coordinate))}


def centered_sample(packet,z):
    p,a,c = (packet[k] for k in ("P0","A","C"))
    u = z-int(packet["z_left"],16)-N//2
    v = p+u*(a-(c*u)//S)
    gf = p//Q+((a//64)*u)//(Q//64)
    d = packet["eT"]-min(packet["eT"],packet["eD"])
    sh = K+d
    g = gf>>d
    b = v+(1<<(sh-1))
    residues = b%(1<<32)
    diff = ((residues-(g<<sh)+(1<<31))%(1<<32))-(1<<31)
    assert g+(diff>>sh)==b>>sh
    return {"input":hx(z),"unwrapped_scaled_numerator_with_bias":b,"bias_residue":hx(residues),
            "g":g,"centered_difference":diff,"rank":b>>sh,"rank_period":1<<(32-sh)}


def main():
    start = t.stamp()
    tick = perf_counter()
    ch,binding = read_chart()
    plan = sorted({k*256+j for k in range(3) for j in (0,85,170,255)}
                  | {i for i,x in enumerate(ch["chart"]) if not x["words"][1]})
    phase = []
    whole, exact = {}, {}
    traces = []
    with TemporaryDirectory(prefix=".mrl-host-",dir=HERE) as temp, ExitStack() as s:
        lib = build(Path(temp),True)
        s.callback(t.release,lib)
        scan = lib.sweep_model
        scan.argtypes, scan.restype = [U,PTR,PTR],U
        val = lib.sweep_exact
        val.argtypes, val.restype = [U,U,PTR],U
        base_sec = perf_counter()
        model_counts = [[0]*3 for _ in LANES]
        for j,p in enumerate(ch["chart"]):
            a,fail = (U*14)(),(U*4)()
            assert not scan(j,a,fail),(j,*map(hx,fail))
            z = list(a)
            if p["words"][1]:
                assert z[13]<p["centered_lift_bound_ticks"]
            else:
                assert z[12:]==[0,0]
            for k in range(len(LANES)):
                cnt = z[3*k:3*k+3]
                assert sum(cnt)==N
                for g,n in enumerate(cnt):
                    model_counts[k][g]+=n
            phase.append([j,*z])
        assert all(sum(c)==HI-LO for c in model_counts)
        census_sec = perf_counter()-base_sec
        whole = {"kind":"all z words and four projections; independent 64-bit polynomial/guard "
                         "model, NOT full exact-c differential",
                 "calls":sum(sum(c) for c in model_counts),
                 "names":["sigmoid+","sigmoid-","tanh+","tanh-"],
                 "full_counts_seam_uncertain_accepted":model_counts,
                 "max_dynamic_ring_crossings_within_one_row":max(z[-2] for z in phase),
                 "max_observed_centered_distance_ticks":max(z[-1] for z in phase),
                 "seconds":census_sec}
        print("complete wide-numerator model",whole,flush=True)
        base_sec = perf_counter()
        cases = [[0]*4 for _ in LANES]
        witness = {}
        for j in plan:
            for k in range(len(LANES)):
                a = (U*12)()
                assert not val(j,k,a),(j,k,*map(hx,a))
                assert list(a)[:3]==phase[j][1+3*k:4+3*k]
                for g in range(4):
                    cases[k][g]+=a[g]
                w = list(map(hx,list(a)[4:7])) if a[3] else None
                if w and str(k) not in witness:
                    witness[str(k)]=analytic_witness(ch["chart"][j],k,w)
                traces.append([j,k,*list(a)[:4],w])
        r0 = ch["chart"][0]
        fn = t.unary(lib,"eik_tanh")
        ft = t.unary(lib,"mrl_tanh")
        ws = [next(w for w in seq if ft(w)>1)
              for seq in (range(LO,LO+N),range(LO+N-1,LO-1,-1))]
        stat = [centered_sample(r0,z)|{"exact_c":hx(fn(z)),"actual_c":hx(ft(z))} for z in ws]
        delta = abs(fn(ws[1])-fn(ws[0]))
        assert all(x["actual_c"]==x["exact_c"] for x in stat)
        assert stat[0]["rank_period"]==stat[1]["rank_period"] and delta>=stat[0]["rank_period"]
        special_count = special_fallback = 0
        for f in FN:
            a,b,ref = [t.unary(lib,n) for n in ("mrl_"+f,"closed_"+f,"eik_"+f)]
            shift = SIG_OFF if f=="sigmoid" else 0
            for sg in (0,SIGN):
                for x in (0,1,0x3fffff,0x7fffff,0x800000,LO+shift-1,LO+shift,
                          HI+shift-1,HI+shift,HI+shift+1,0x7f800000,0x7f800001,0x7fc00001):
                    w = x|sg
                    assert b(w)==ref(w)
                    special_count+=1
                    special_fallback+=a(w)<=1
        exact = {"plan_rows":plan,"all_words_of_each_selected_row_both_signs_both_functions":True,
                 "counts_seam_uncertain_accepted_unguarded_mismatches_per_lane":cases,
                 "calls":N*len(plan)*len(LANES),
                 "actual_exact_c_fallback_calls_inside_plan":sum(c[0]+c[1] for c in cases),
                 "directed_special_calls":special_count,"directed_special_fallback_calls":special_fallback,
                 "model_vs_exact_c_mismatch_after_fallback":0,"unprotected_witnesses":witness,
                 "seconds":perf_counter()-base_sec}
    raw = "".join(json.dumps(row,separators=(",",":"))+"\n" for row in
                  ([["model",*r] for r in phase]+[["exact",*r] for r in traces])).encode("ascii")
    gz = gzip.compress(raw,mtime=0)
    (HERE/"host-rows.jsonl.gz").write_bytes(gz)
    info = {"start":start,"end":t.stamp(),"wall_seconds":perf_counter()-tick,
            "chart_sha256":binding,
            "sources_sha256":{f:SHA((HERE/f).read_bytes()) for f in ("host.py","verify.c")},
            "host":{"platform":platform.platform(),"processor":os.getenv("PROCESSOR_IDENTIFIER"),
                    "python":sys.version,
                    "gcc":sp.check_output([os.environ.get("CC","gcc"),"--version"],text=True).splitlines()[0]},
            "exact_template_sha256":t.HASH["template.c"],"exact_header_sha256":t.HASH["eik.h"],
            "whole_route_integer_model":whole,"selected_full_rows_exact_c":exact,
            "constant_offset_lift_counterexample":{"exact_raw_word_span":delta,"words":stat},
            "trace":{"rows":len(raw.splitlines()),"raw_sha256":SHA(raw),"gzip_sha256":SHA(gz)}}
    (HERE/"host.json").write_bytes((json.dumps(info,indent=2)+"\n").encode("ascii"))
    print({k:v for k,v in exact.items() if k!="unprotected_witnesses"},flush=True)


if __name__=="__main__":
    main()
