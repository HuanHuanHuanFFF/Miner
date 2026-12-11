"""Two additional liftings of the exact same central 32-bit rank."""
from fractions import Fraction as F
import json
import struct
from synth import HERE,LO,O,M,T,S,load,digest,sha,save,make

MODES=("plain","lift","factor")


def expand():
    old,inc,s=make()
    assert digest(old)==sha("bank.bin") and digest(inc)==sha("bank.inc")
    assert s==json.loads((HERE/"design.json").read_bytes()) and s["live"]==15
    e=load("embedded-step/synth.py")
    hull=load("octave-step/synth.py").polynomial
    records=[]
    table=[]
    for i,r in enumerate(s["rows"]):
        if r["kind"]=="seam":
            table.append(0)
            continue
        E=r["E"]
        x=F(257+2*i,256)
        y=[z*(1<<(31-E)) for z in e.exp(x)]
        off=256*((126+E)*M-O)
        R=e.same(round(v+off+144) for v in y)
        A=16384+((R>>17)&16383)
        W=128*(R%131072)+32*A
        M1=A*T
        U=W+M1
        M2=((U+65535)>>16)*T
        Lift=M1+((M2+255)>>8)
        # P = R - floor(m/64+floor(U/65536)*t/16384)
        def shifted(v):
            return hull([v+off+144-R-F(1,2),
                         -v/256+F(A*T,64)+F(W-32768,32768),
                         v/(2*256**2)-A,-v/(6*256**3)])
        rem=e.exp(x-F(1,256))[1]*(1<<(31-E))/(24*256**4)
        err=max(map(shifted,y))+F(3,2)+rem
        # z=-512t+floor(t(t-32)/32768); the high multiply is signed x unsigned.
        # The second floor is also downward. Bound both by one tick each.
        H=R|S
        assert max(abs(H-y0) for y0 in y)<145
        def factor(v):
            return hull([v+off+144-R,
                         -v/256+F(H*((512*T)+32),2*S),
                         v/(2*256**2)-F(H*T,2*S),-v/(6*256**3)])
        err2=max(map(factor,y))+2+rem
        limits=[M1,U,M2,Lift,T*(T+32),T*512+T+32]
        assert max(limits)<S
        radius=max((Lift+63)>>6,limits[-1])
        assert 0<R-radius<R+radius<2*S
        assert max(err,err2)<16
        records.append({"i":i,"max_abs":limits,"bounds_micro":[1+int(v*10**6) for v in (err,err2)]})
        table.append(R)
    assert len(table)==128 and len(records)==127
    binary=struct.pack("<128I",*table)
    text=("static const uint32_t table[128] = {\n"+"".join("  %du,\n"%v for v in table)+"};\n").encode()
    return binary,text,{"driver":sha("lift.py"),"first":sha("design.json"),"data":digest(binary),
                        "inc":digest(text),"bounds":list(map(max,zip(*(r["bounds_micro"] for r in records)))),
                        "live":len(records),"rows":records}


if __name__=="__main__":
    b,c,d=expand()
    (HERE/"center.bin").write_bytes(b)
    (HERE/"center.inc").write_bytes(c)
    save("proof.json",d)
    print(d["live"],d["bounds"])
