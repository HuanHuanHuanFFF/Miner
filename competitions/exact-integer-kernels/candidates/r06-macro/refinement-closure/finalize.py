"""Join measured handoff costs to the gated envelope, and audit Cayley ties."""
from collections import Counter
from contextlib import ExitStack
import ctypes as ct
from fractions import Fraction as F
import gzip
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from budget import ARCH, FN, HERE, WEIGHT, tools
from check import INF, audit_template, gnum


def closure_ratios(base, checks):
    rec=base["tagged_trace"]
    pack=(HERE/"tagged-development.jsonl.gz").read_bytes()
    zipraw=gzip.decompress(pack)
    assert tools.sha(pack)==rec["gzip_sha256"] and tools.sha(zipraw)==rec["raw_sha256"]
    series={}
    for row in zipraw.splitlines():
        a,f,w,t,n=json.loads(row)
        series.setdefault((a,f),[]).append((int(w,16),t,n))
    assert all(len(v)==6728 for v in series.values())
    out={}
    for entry in ("rc_regs","rc_entry"):
        rates={a:checks["target_handoff"][a]["trace"][entry]["commit"]["min"] for a in ARCH}
        for scope in ("tagged","expanded"):
            log=hard=0.
            for (a,f), rows in series.items():
                p0,p1=[0.]*3,[0.]*3
                for w,tag,n in rows:
                    chose=tag or (scope=="expanded" and n>=(40 if a==ARCH[0] else 55))
                    v=min(n,rates[a]) if chose else n
                    for j,p in enumerate(tools.weight(w)):
                        p0[j]+=p*n
                        p1[j]+=p*v
                log+=sum(q*math.log(y/x) for q,x,y in zip(WEIGHT,p0,p1))
                hard+=WEIGHT[3]*math.log(min(1,rates[a]/base["aggregate_means_and_p999"][a][f]["hard"]["mean"]))
            out[f"{entry}/{scope}"]={"entry_instruction_counts":rates,
                "frozen_hard_ratio":math.exp(log/6),"gift_all_hard_ratio":math.exp((log+hard)/6)}
    return out


WRAP = """
uint32_t rc_test_midpoint(const uint32_t *a, const uint32_t *b, uint32_t lo) {
    rc_big A={{0}}, D={{0}};
    for(uint32_t i=0;i<13u;++i) { A.v[i]=a[i]; D.v[i]=b[i]; }
    if (lo==0x7f800000u) return rc_initial_round(A,&D,12);
    return rc_upper_in_same_cell(&A,&D,lo,12);
}
"""


def tie_audit(c):
    words={0,1,2,0x007ffffe,0x007fffff,0x00800000,0x00800001}
    for i in range(1,127):
        words.update(((i<<23), (i<<23)+1, ((i+1)<<23)-1))
    z=1<<192
    def limbs(x):
        y=x*z
        assert y.denominator==1 and 0<=y<z*65536
        y=int(y)
        return (ct.c_uint32*13)(*((y>>(16*i))&65535 for i in range(13)))
    hits=Counter()
    audits=[]
    with TemporaryDirectory(prefix=".rc-tie-",dir=HERE) as tmp, ExitStack() as stack:
        p=Path(tmp)
        src=p/"round-bound.c"
        src.write_bytes((c+WRAP).encode("ascii"))
        lib=tools.compile_dll(p,src,"cayley_tie",sanitize=True)
        stack.callback(tools.release,lib)
        run=lib.rc_test_midpoint
        run.argtypes=[ct.POINTER(ct.c_uint32)]*2+[ct.c_uint32]
        run.restype=ct.c_uint32
        for d in (F(1), F(7,8), F(33,16)):
            den=limbs(d)
            for lo in sorted(words):
                left, right=gnum(lo),gnum(lo+1)
                for t in (F(-1,1024), F(0), F(1,1024)):
                    q=limbs((left+(F(1,2)+t)*(right-left))*d)
                    r=run(q,den,INF)
                    same=run(q,den,lo)
                    want=lo+int(t>0 or (t==0 and (lo&1)))
                    assert r==want and same==int(want==lo),(lo,t,r,want,same)
                    hits[str(t)]+=1
                    audits.append([f"{lo:08x}",str(t),str(d),f"{r:08x}",same])
    raw=b"".join(json.dumps(q,separators=(",",":")).encode()+b"\n" for q in audits)
    out=gzip.compress(raw,mtime=0)
    (HERE/"cayley-tie-witnesses.jsonl.gz").write_bytes(out)
    return {"per_offset":hits,"case_count":len(audits),"mismatch":0,
            "temporary_wrapper_source_sha256":tools.sha((c+WRAP).encode("ascii")),
            "raw_sha256":tools.sha(raw),"gzip_sha256":tools.sha(out)}


def main():
    b=(HERE/"budget-receipt.json").read_bytes()
    k=(HERE/"check-receipt.json").read_bytes()
    base,checks=json.loads(b),json.loads(k)
    c=(HERE/"cayley.c").read_text("ascii")
    adapter=audit_template(c)
    assert tools.sha(adapter)==checks["sources"]["cayley_adapter_sha256"]
    (HERE/"cayley-entry.c").write_bytes(adapter)
    result={"end":tools.stamp(),"seed":None,"budget_receipt_sha256":tools.sha(b),
            "check_receipt_sha256":tools.sha(k),
            "script_sha256":tools.sha((HERE/"finalize.py").read_bytes()),
            "counterfactual":"Keep old eik_exp, size and tail fixed; free selection of cheaper old vs new cost, "
              "also freely gift all 4 Hard lanes the measured handoff cost where useful. "
              "No upstream ABI/producer cost. Not official S or all-input lower bound.",
            "actual_cost_in_optimistic_model":closure_ratios(base,checks),
            "tie_audit":tie_audit(c)}
    (HERE/"decision-receipt.json").write_bytes((json.dumps(result,indent=2)+"\n").encode("ascii"))
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
