"""All true-prefix spans vs wide integer model; fixed complete prefixes vs exact-c."""
from contextlib import ExitStack
import ctypes as ct
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from common import HERE,t,SHA,hx,key,SIGN,LO,HI,B,PLO,PHI,build
from synth import load,pref
from layout import bind

U = ct.c_uint32
PTR = ct.POINTER(U)
PLAN_J = (0,63,255,511,767,1023)


def ranges(cuts):
    bands = ((key((HI-1)|SIGN),key(LO|SIGN)+1,"-"),(key(LO),key(HI),"+"))
    for p,a,b in zip(range(PLO,PHI),cuts,cuts[1:]):
        for lo,hi,s in bands:
            l,h = max(a,lo),min(b,hi)
            if l<h:
                yield p,l,h,s


def main():
    start = t.stamp(); tm = perf_counter()
    s,cuts,sha = load()
    checks = list(ranges(cuts))
    cal = {"-":[0]*6,"+":[0]*6}
    exc = {"-":[0]*3,"+":[0]*3}
    logs, exact_spans = [],[]
    witness, rings = {},[]
    with TemporaryDirectory(prefix=".oa-host-",dir=HERE) as tmp, ExitStack() as stack:
        lib = build(Path(tmp),True)
        stack.callback(t.release,lib)
        model, exact = lib.sweep_model,lib.sweep_exact
        model.argtypes,model.restype = [U,U,U,PTR,PTR],U
        exact.argtypes,exact.restype = [U,U,U,PTR],U
        split = perf_counter()
        for p,l,h,sg in checks:
            buf,fail = (U*6)(),(U*4)()
            z = model(p,l,h,buf,fail)
            assert z==0,(z,p,hx(l),hx(h),list(map(hx,fail)))
            assert buf[0]==h-l and buf[1]+buf[2]<=buf[0]
            for j,x in enumerate(buf):
                cal[sg][j] = (cal[sg][j]+x if j<4 else max(cal[sg][j],x))
            if p%B in PLAN_J:
                exact_spans.append((p,l,h,sg,buf[1]))
            logs.append(["wide",p,l,h,sg,*buf])
        assert all(x[0]==HI-LO for x in cal.values())
        model_time = perf_counter()-split
        print("complete input-domain integer check",cal,model_time,flush=True)
        split = perf_counter()
        for p,l,h,sg,miss in exact_spans:
            buf = (U*11)()
            z = exact(p,l,h,buf)
            assert z==0,(z,p,hx(l),hx(h),list(map(hx,buf)))
            assert buf[0]==h-l and buf[1]==miss
            for j in range(3):
                exc[sg][j]+=buf[j]
            row = list(map(hx,buf[3:6])) if buf[2] else None
            if row and sg not in witness:
                witness[sg] = {"prefix":p,"input":row[0],"unguarded":row[1],"exact_c":row[2]}
            logs.append(["exact",p,l,h,sg,*list(buf)[:3],row])
        ref,closed,probe = bind(lib,"eik_exp",1),bind(lib,"closed_exp"),bind(lib,"exp_with_prefix")
        for w in (0xbf317218,0x3f317218,0x00000000,0x80000000,0x7fc00042,0xff800000,
                  LO-1,LO,HI-1,HI,LO|SIGN,HI|SIGN):
            p = pref(w,cuts)
            y = closed(w,p)
            assert y==ref(w)
            rings.append([hx(w),p,hx(probe(w,p)),hx(y)])
        exact_time = perf_counter()-split
    data = "".join(json.dumps(r,separators=(",",":"))+"\n" for r in logs).encode("ascii")
    gz = gzip.compress(data,mtime=0)
    (HERE/"host-regions.jsonl.gz").write_bytes(gz)
    rec = {"start":start,"end":t.stamp(),"wall_seconds":perf_counter()-tm,"synth_sha256":sha,
           "sources_sha256":{f:SHA((HERE/f).read_bytes()) for f in ("host.py","verify.c","layout.py")},
           "fixed_exact_c_sha256":t.HASH["template.c"],"fixed_header_sha256":t.HASH["eik.h"],
           "model":{"comparison":"C against unwrapped integer model, not full exact-c",
                    "counts_total_unsure_prefix_carry_binade_carry_maxR_maxU":cal,
                    "total_words":sum(row[0] for row in cal.values()),"output_prefix_spans":len(checks),
                    "seconds":model_time},
           "exact_c":{"fixed_j":PLAN_J,"whole_inverse_prefix_spans_clipped_only_by_domain":len(exact_spans),
                      "total_words":sum(row[0] for row in exc.values()),
                      "counts_total_fallback_unsafe_mismatch":exc,
                      "actual_closed_entry_mismatches":0,"directed_closed_cases":rings,
                      "unguarded_counterexample":witness,"seconds":exact_time},
            "trace":{"rows":len(logs),"raw_sha256":SHA(data),"gzip_sha256":SHA(gz)}}
    (HERE/"host.json").write_bytes((json.dumps(rec,indent=2)+"\n").encode("ascii"))
    print(json.dumps(rec["exact_c"],indent=2))


if __name__=="__main__":
    main()
