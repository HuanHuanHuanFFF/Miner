"""Exact integer interval audit of every 9-bit suffix in the short exp core."""

import argparse
import json
from pathlib import Path
import re

from build import BASE, HERE, PIN, sha

WRAP=1<<32
S32=1<<31


def signed32(x):
    return ((x+S32)&(WRAP-1))-S32


def i32(q):
    a,b=q
    assert -S32<=a<=b<S32,q
    return q


def product(a,b):
    p=[i*j for i in a for j in b]
    return i32((min(p),max(p)))


def bounds(base):
    data=base.decode("ascii")
    assert data.count("struct t_ep {uint32_t t_q,t_v,t_p,t_aux;};")==1
    table=data.split("static const struct t_ep t_eps[]={",1)[1].split("};",1)[0]
    # The hot residual indexes only the first 512 entries; reject if the
    # source encoding of one of those entries no longer parses literally.
    rows=[l.strip() for l in table.splitlines() if l.strip()]
    aux=[]
    for line in rows[:512]:
        m=re.fullmatch(r"\{(\d+)u,(\d+)u,(\d+)u,(\d+)u\},",line)
        assert m,line
        aux.append(int(m[4]))
    assert len(aux)==512 and all(0<=t<WRAP for t in aux)
    raw=json.loads((HERE/"build.json").read_bytes())
    assert raw["base_sha256"]==PIN
    rec=[]
    for negative in (False,True):
        for r in raw["invariants"]:
            s=r["row"]
            e=118+s
            origin=(e<<23)|((1<<31) if negative else 0)
            B=r["negative_bias" if negative else "positive_bias"]
            C,K=r["C"],r["K"]
            span=511<<(s+9)
            safety={}
            split=0
            for w in range(origin,origin+(1<<23),512):
                h=(w>>9)*C
                q=((B+(h if negative else -h))&(WRAP-1))>>15
                i0=signed32(q*K*(1 if negative else -1)-(w<<(s+9)))
                if i0-span>=-S32:
                    parts=((i0-span,i0),)
                else:
                    parts=((-S32,i0),(i0-span+WRAP,S32-1))
                    split+=1
                t=aux[q&511]
                a,b=t>>22,((t<<10)&(WRAP-1))>>17
                for j in parts:
                    S=i32((a*(j[0]>>10),a*(j[1]>>10)))
                    d=tuple(v>>17 for v in S)
                    D=i32((b+d[0],b+d[1]) if negative else (b-d[1],b-d[0]))
                    DD=product(D,(j[0]>>16,j[1]>>16))
                    SS=i32((S[0]+(DD[0]>>9),S[1]+(DD[1]>>9)))
                    for label,(low,high) in (("q",(q,q)),("p_signed",j),
                                              ("S_initial",S),("D",D),("D_times_shift",DD),("S_final",SS)):
                        old_min,old_max=safety.get(label,(low,high))
                        safety[label]=[min(low,old_min),max(high,old_max)]
            rec.append(dict(negative=negative,input_exponent=e-127,
                            prefix_tiles=1<<14,suffix_words_per_tile=512,signed_wrap_tiles=split,
                            enclosure=safety))
    return rec


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out",type=Path)
    args=ap.parse_args()
    base=BASE.read_bytes()
    assert sha(base)==PIN
    data={"source_sha256":PIN,"shape_source_sha256":sha((HERE/"kernels.c.inc").read_bytes()),
          "scope":"short exp unsigned range reduction and all signed polynomial intermediates; excludes inherited slow helpers",
          "assumptions":["fixed 32-bit integer widths", "fixed compilers' arithmetic signed right shift"],
          "total_covered_words":2*12*(1<<23),"rows":bounds(base)}
    args.out.write_text(json.dumps(data,indent=2)+"\n",encoding="ascii",newline="\n")
    print("checked",data["total_covered_words"],"words by",2*12*(1<<14),"exact interval tiles")


if __name__=="__main__":
    main()
