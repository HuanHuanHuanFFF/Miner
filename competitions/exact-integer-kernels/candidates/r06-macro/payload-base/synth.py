"""One 16-byte row, includes a base word whose low half is the cubic."""
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
import json
from math import factorial
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
START,N,S,Q = 0x3f800000,1<<18,1<<31,1<<32
FN = ("exp","sigmoid","tanh")
ARCH = ("rv32im","thumbv6m")
PINS={"scaled-carry/seams.py":"086c622259e7dc6cad40d941905a55a76468b5538a801f7d471f9f388fc46928",
      "scaled-carry/grid.py":"01b0886a75a369f249c7b141f105dc26e9db3dae75f39d819d28a5d94ddc5b5a",
      "fused-coordinate/test.py":"77a42bd78cb0fcc3cc285b83bc0ab0f991a5ba528fe47f54a6b5c6aff6b88e3e",
      "fused-coordinate/design.py":"fb284a2ad804358ea3a710f81719544c3a161105511ca56b1bbce5d8d59a8113",
      "fused-coordinate/target.py":"3578d9807a8af795821ded18a9fd224ab8746687398e1603750f2fe845679b12",
      "central-budget/screen.py":"aa275c653fbbf93dbae82e57238cb63612eecc4dd77358756fb59b6e1543260a"}


def digest(b):
    return sha256(b).hexdigest()


def sha(p):
    return digest((HERE/p).read_bytes())


def save(n,v):
    (HERE/n).write_bytes((json.dumps(v,indent=2)+"\n").encode())


def helper(n):
    p=HERE.parent/n
    assert all(sha(HERE.parent/k)==h for k,h in PINS.items())
    sys.path.insert(0,str(p.parent))
    try:
        s=util.spec_from_file_location("payload_"+p.stem,p)
        m=util.module_from_spec(s)
        s.loader.exec_module(m)
        return m
    finally:
        sys.path.pop(0)


def exponent(z):
    k=z.numerator.bit_length()-z.denominator.bit_length()
    return k-int(F(2)**k>z)


def project(g,w,engine):
    a,b=engine.bounds(w)
    func=(lambda v:v,lambda v:1/v,lambda v:v/(1+v),lambda v:1/(1+v),
          lambda v:(v*v-1)/(v*v+1))[g]
    return sorted(func(F(t,engine.ONE)) for t in (a,b))


def single(values):
    a,b=values
    assert a==b
    return a


def make():
    s=helper("scaled-carry/seams.py")
    engine=s.helper("astra-front/audit.py")
    table=[None]*192
    proofs=[]
    zero=(0,0,0,0)
    for f in range(3):
        for sign in (0,1):
            g=min(4,2*f+sign)
            polynomials=list(s.derivs(g))
            # Parent generates coefficients through degree four. Bound its
            # remainder using one more application of the differential law.
            dy=polynomials[1]
            p4=polynomials[-1]
            p5=[0]*(len(dy)+len(p4)-2)
            for a,v in enumerate(p4[1:],1):
                for b,z in enumerate(dy):
                    p5[a+b-1]+=a*v*z
            polynomials.append(p5)
            for j in range(32):
                w=START+j*N
                raw=w+sign*S
                i=64*f+(((raw^(raw<<8))>>26)&63)
                assert table[i] is None
                assert i==64*f+((((raw+N-1)^((raw+N-1)<<8))>>26)&63)
                a,b=(project(g,t,engine) for t in (w,w+N-1))
                l,h=min(a+b),max(a+b)
                lo,hi=exponent(l),exponent(h)
                row={"fn":FN[f],"w":f"{raw:08x}","index":i,"out":[lo,hi]}
                table[i]=zero
                proofs.append(row)
                if lo!=hi:
                    row["reason"]="seam"
                    continue
                off=((126+lo)<<23)+(S if f==2 and sign else 0)
                scale=1<<(31-lo)
                center=project(g,w+N//2,engine)
                def coef(k,ends):
                    return [sum(v*ends[t if v>=0 else 1-t]**j for j,v in enumerate(polynomials[k]))
                            *scale/F(factorial(k)*32**k) for t in (0,1)]
                pts=[coef(k,center) for k in range(5)]
                c3=single(round(v) for v in pts[3])
                c2=single(round(pts[2][k]+pts[4][k]/4) for k in (0,1))
                c1=single(round(v) for v in pts[1])
                B=single(round(pts[0][k]-pts[4][1-k]/128) for k in (0,1))
                # The same H is used unmasked as final word and signed-low as c3.
                H=((off+(B>>8)-(1<<22))&0xffff0000)|(c3&65535)
                c0=B+256*(off-H)+136
                v2=abs(c2)+(abs(c3)+1)//2+2
                v1=abs(c1)+(v2+1)//2+2
                # Both signed products and every column of the low-only variant.
                limits=[v1,v2,(N//2)*((max(v1,v2)+16383)//16384),
                        (N//2)*16383,abs(c3)*(N//16)]
                # Quantization, fourth-to-cubic minimax reduction and fifth remainder.
                intrinsic=F(15,16)+max(map(abs,pts[4]))/128+max(map(abs,coef(5,[l,h])))/32
                first=1+F(7*abs(c3),N)
                spliterr=intrinsic+first/4+1+2
                fullerr=intrinsic+F(7,4)
                extent=(v1+1)//2+2
                row.update({"full_millitick":int(fullerr*1000)+1,
                            "split_millitick":int(spliterr*1000)+1,
                            "limits":limits,"p_range":[c0-extent,c0+extent],"c3":c3})
                if not (-32768<=c3<32768 and max(limits)<S and 0<c0-extent<c0+extent<Q):
                    row["reason"]="width"
                elif max(fullerr,spliterr)>=8:
                    row["reason"]="precision"
                else:
                    row["reason"]="active"
                    table[i]=(H,c0,c1,c2)
    return table,proofs


def encode(table):
    binary=b"".join(struct.pack("<IIii",*v) for v in table)
    c="static const struct cell rows[192] = {\n"+"".join("  {%du,%du,%d,%d},\n"%v for v in table)+"};\n"
    return binary,c.encode("ascii")


def main():
    from collections import Counter
    table,proofs=make()
    binary,source=encode(table)
    (HERE/"bank.inc").write_bytes(source)
    (HERE/"bank.bin").write_bytes(binary)
    tally=Counter(p["reason"] for p in proofs)
    print(tally)
    for mode in ("full","split"):
        print(mode,max(p[mode+"_millitick"] for p in proofs if p["reason"]=="active"))
    save("design.json",{"generator":sha("synth.py"),"freeze":sha("PLAN.md"),"parents":PINS,
                        "table":digest(binary),"inc":digest(source),"bytes":len(binary),
                        "tally":dict(tally),"rows":proofs})


if __name__=="__main__":
    main()
