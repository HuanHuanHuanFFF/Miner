"""One-table feedback quotient in the negative exp binade; no scoring inputs."""

import argparse
from decimal import Decimal, localcontext
from fractions import Fraction as F
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
HEADER = ROOT/".runtime/eik-r01/eik.h"
EXACT = ROOT/".runtime/eik-r01/template.c"
HEADER_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
EXACT_SHA = "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
H = 1 << 23
PH = 8


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bounds(u):
    x = (Decimal(u) - (2*H-1))/H
    p = x.exp()
    return F(p.next_minus()), F(p.next_plus())


def anchors(bits):
    rows = []
    b = 1 << bits
    D = 1 << (31-bits)
    last = b-1
    cutoff = 1 << (24-(31-bits))
    k_max = (last+cutoff//2)//cutoff
    defer = {"cross_binade": 0, "overflow": 0}
    n_hi = p_hi = 0
    with localcontext(prec=70):
        for u in range(0, H, b):
            yl, yh = bounds(u)
            e = -2 if yl >= F(1,4) else -3
            if yh >= F(2)**(e+1) or bounds(u+last)[1] >= F(2)**(e+1):
                rows.append(0)
                defer["cross_binade"] += 1
                continue
            assert F(2)**e <= yl <= yh
            lo, hi = [v*(1 << (23-e)) for v in (yl, yh)]
            q = int((lo+F(1,2))*(1 << PH))
            assert q == int((hi+F(1,2))*(1 << PH))
            base, ph = divmod(q, 1 << PH)
            if base >= 2*H:
                rows.append(0)
                defer["cross_binade"] += 1
                continue
            assert H <= base < 2*H
            anchor = (base+((e+2)*H))*(1 << PH)+ph
            slope = (base+(H//D)//2)//(H//D)
            n_max = slope*last + ph*(D >> PH)
            p_max = n_max+(n_max//D)*k_max
            if p_max >= 1 << 32:
                rows.append(0)
                defer["overflow"] += 1
                continue
            n_hi, p_hi = max(n_hi,n_max), max(p_hi,p_max)
            assert anchor > 0 and anchor < 1 << 32
            rows.append(anchor)
    # Biased rank z(t) = M*exp(t/H)+1/2-floor(M+1/2).
    # Replace its increment by M*(t/H)/(1-t/(2H)). Power series give
    # its signed remainder [0, M*(t/H)^3/(4*(1-t/(2H)))].
    z = F(last,H)
    pade_err = (2*H)*z**3/(4*(1-z/2))
    d_min = D-k_max
    # Fixed D quantization errors:
    # floor 8-bit phase, round slope derived from integer anchor, and
    # round k. |M-base| <= 1/2 and |phase| < 1.
    num_err = F(D,1 << PH)+(F(1,2)+F(D,H))*last
    ideal_rank_max = 1+2*last/(1-z/2)
    q_err = pade_err+(num_err+ideal_rank_max/2)/d_min
    # Let n = D*q0 + rem. n/(D-k) - (n + q0*k)/D
    # = (rem + q0*k)*k/(D*(D-k)). All terms are nonnegative.
    feedback_err = F((D-1+(n_hi//D)*k_max)*k_max,D*d_min)
    return rows, dict(
        residual_bits=bits, rows=len(rows), table_bytes=4*len(rows),
        deferred=defer, largest_n=n_hi, largest_p=p_hi, D=D,
        quotient_bound_ulp=str(q_err), feedback_extra_bound_ulp=str(feedback_err),
        quotient_guard=math.ceil(D*q_err),
        feedback_guard=math.ceil(D*(q_err+feedback_err)),
    )


def source(rows, info, division):
    guard = info["quotient_guard"] if division else info["feedback_guard"]
    head = (f"#define FQ_BITS {info['residual_bits']}u\n"
            f"#define FQ_D_BITS {info['D'].bit_length()-1}u\n"
            f"#define FQ_PHASE {PH}u\n#define FQ_GUARD {guard}u\n#define FQ_DIV {int(division)}\n"
            f"static const uint32_t fq_anchors[{len(rows)}]={{\n")
    body = "".join(",".join(f"0x{x:08x}u" for x in rows[i:i+10])+",\n"
                   for i in range(0,len(rows),10))
    return head+body+"};\n"+(HERE/"kernel.c.inc").read_text(encoding="ascii")


def run_many(bits, out, emit=None):
    assert sha(EXACT)==EXACT_SHA and sha(HEADER)==HEADER_SHA
    cc = os.environ.get("CC","gcc")
    flags = [cc, "-O2", "-std=c11", "-ffreestanding", "-fno-builtin",
             "-include", str(HEADER)]
    receipt={"scope":"standalone exp[-2,-1] prototype, no fallback and no official score",
             "exact_c_sha256":EXACT_SHA,"header_sha256":HEADER_SHA,"rows":[]}
    with tempfile.TemporaryDirectory(prefix="eik-r05-feedback-",dir=ROOT/".runtime") as td:
        tmp=Path(td)
        ref,exe=tmp/"ref.o",tmp/("check.exe" if os.name=="nt" else "check")
        subprocess.run(flags+["-c","-Deik_exp=reference_exp",str(EXACT),"-o",str(ref)],check=True)
        for b in bits:
            rows,info=anchors(b)
            for mode in (True,False):
                c=source(rows,info,mode)
                path=tmp/"probe.inc"
                path.write_text(c,encoding="ascii",newline="\n")
                subprocess.run(flags+["-fsanitize=undefined",
                               "-fsanitize-undefined-trap-on-error","-I",str(tmp),
                               str(HERE/"check.c"),str(ref),"-o",str(exe)],check=True)
                key="div" if mode else "feedback"
                result=json.loads(subprocess.check_output([str(exe)]))
                receipt["rows"].append(dict(info, mode=key, probe_sha256=sha(path), **result))
                if emit == (b,key):
                    (HERE/f"probe-{key}.c").write_text(
                        c+"\nuint32_t eik_exp(uint32_t w) { return fq_exp(w); }\n",
                        encoding="ascii",newline="\n")
                print(b,key,result,flush=True)
    out.write_text(json.dumps(receipt,indent=2)+"\n",encoding="ascii",newline="\n")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("result",type=Path)
    p.add_argument("--bits",type=int,nargs="+",default=[11,12,13],choices=[10,11,12,13])
    p.add_argument("--emit",nargs=2)
    args=p.parse_args()
    run_many(args.bits,args.result,None if not args.emit else (int(args.emit[0]),args.emit[1]))


if __name__=="__main__":
    main()
