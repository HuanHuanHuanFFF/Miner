"""Recheck the saved witnesses and independently enclose active outputs."""
import gzip
from hashlib import sha256
import json
from math import factorial
from pathlib import Path

HERE=Path(__file__).resolve().parent
Q=1<<256
B=1<<23
SIGN=1<<31
INF=255*B


def dyadic(w):
    """Binary32 magnitude in units of 2^-149, including the virtual overflow neighbour."""
    e=w>>23
    return w if not e else (B+w%B)<<(e-1)


def certify(f,w,raw):
    # Active words satisfy |x|<=128 and, for tanh, |2x|<=32.
    y=raw&(SIGN-1)
    assert y<=INF and raw-y==((w&SIGN) if f=="tanh" else 0)
    arg=dyadic(w&(SIGN-1))<<(256-149-8+(f=="tanh"))
    assert 0<arg<Q//2
    # Integer intervals around sum_0^64 z^j/j!, then 8 outward squarings.
    # For z<1/2, the tail < 2^-64/65! < 2^-256.
    a=b=u=v=Q
    for j in range(1,65):
        u=u*arg//(Q*j)
        v=-((-v*arg)//(Q*j))
        a+=u
        b+=v
    b+=1
    for _ in range(8):
        a=a*a//Q
        b=-((-b*b)//Q)
    if f=="exp":
        lo,hi=((Q,b),(Q,a)) if w&SIGN else ((a,Q),(b,Q))
    elif f=="sigmoid":
        lo,hi=((Q,Q+b),(Q,Q+a)) if w&SIGN else ((a,Q+a),(b,Q+b))
    else:
        assert f=="tanh"
        lo,hi=(a-Q,a+Q),(b-Q,b+Q)
    if y:
        assert lo[0]<<150 > (dyadic(y-1)+dyadic(y))*lo[1]
    if y<INF:
        assert hi[0]<<150 < (dyadic(y+1)+dyadic(y))*hi[1]


def digest(x):
    return sha256(x).hexdigest()


def main():
    tested={}
    for pfx in ("","flat-"):
        report=json.loads((HERE/(pfx+"result.json")).read_bytes())
        trace=(HERE/(pfx+"trace.jsonl.gz")).read_bytes()
        assert digest(trace)==report["trace_sha256"]
        assert digest((HERE/(pfx+"probe.c")).read_bytes())==report["source_sha256"]
        for t,row in report["targets"].items():
            assert digest((HERE/(pfx+t+".s")).read_bytes())==row["asm_sha256"]
        active={}
        for raw in gzip.decompress(trace).splitlines():
            f,w,i,r,kind,y,zero,*ns=json.loads(raw)
            if i<0:
                continue
            active[f,w]=y
            if (f,w) in tested:
                assert tested[f,w]==y
            else:
                certify(f,w,y)
                tested[f,w]=y
    archive=(HERE/"witness.json").read_bytes()
    proof=json.loads(archive)
    assert proof["flat_trace_sha256"]==digest(trace)
    totals={k:[0,0,0] for k in proof["summary"]}
    seen=set()
    for row in proof["rows"]:
        f,i=row["f"],row["i"]
        assert (f,i) not in seen
        seen.add((f,i))
        word=i<<23
        y0=active[f,word]
        y1=active[f,word+B-1]
        assert [y0,y1]==row["end_ranks"] and abs(y0-y1)<SIGN
        s=max(j for j in range(32) if abs(y0-y1)<1<<(32-j))
        assert s==row["smax"]
        dag=row["dag16"]
        if dag:
            h,d=dag["h"],dag["d"]
            assert 16<=h<=21 and 1<=d<=7
            fac=factorial(d)
            power=0
            while not fac%2:
                power+=1
                fac//=2
            v=min(16,d*(h-16)+power)
            assert v==dag["v"] and v>s
            w0=word+(dag["i"]<<16)
            assert word<=w0 and w0+(d<<h)<word+B
            y=[active[f,w0+(j<<h)] for j in range(d+1)]
            assert y==dag["y"]
            while len(y)>1:
                y=[b-a for a,b in zip(y,y[1:])]
            residue=abs(y[0])%(1<<(v-s))
            assert y[0]==dag["delta"] and min(residue,(1<<(v-s))-residue)>=1<<(d-1)
        p=row["parallel"]
        residues=p["non_neighbours"]
        if residues:
            h,gap=p["h"],p["index_gap"]<<16
            assert 16<=h<=22 and h>s and gap%(1<<h)==0
            mod=1<<(h-s)
            starts=[word+(a<<16) for a in p["indices"]]
            assert mod==p["modulus"] and len({w%(1<<h) for w in starts})==1
            assert min(starts)>=word and max(starts)+gap<word+B
            assert [(active[f,w+gap]-active[f,w])%mod for w in starts]==residues
            assert len(set(residues))==len(residues)
            assert not (set(residues)&{(v+1)%mod for v in residues})
        expected={"dag16":bool(dag),"sum1":len(residues)>4,"sum2":len(residues)>16,
                  "adaptive_dag16_or_sum2":bool(dag) and len(residues)>16}
        assert expected==row["reject"]
        for key,failed in expected.items():
            totals[key][proof["functions"].index(f)]+=failed
    for key,counts in totals.items():
        assert counts==proof["summary"][key]["counts"]
    result={"witness_sha256":digest(archive),"method":"Q256 outward exponential, 64 terms plus constant, 8 squarings, rational midpoint test",
            "indexed_distinct_function_words":len(tested),"varying_rows_rechecked":len(seen),
            "row_order":proof["functions"],"rechecked_rejections":totals}
    print(result)
    (HERE/"audit.json").write_bytes((json.dumps(result,indent=2)+"\n").encode("ascii"))


if __name__=="__main__":
    main()
