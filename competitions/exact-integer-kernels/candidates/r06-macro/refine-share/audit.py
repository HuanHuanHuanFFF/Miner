"""Check optimality witnesses and classify all side decisions independently."""
from decimal import Decimal,localcontext
from datetime import datetime
from pathlib import Path
import gzip
import json
import platform
import struct
import sys
import numpy as np
from fit import HERE,base,table,bounds,sha,dump,E


def main():
    C,D,H=[json.loads((HERE/(n+".json")).read_bytes()) for n in ("color","cuts","host")]
    samples=bounds()
    bank=table()
    def validate(key,low):
        l,w=key
        i=(w-0xbf800000)>>16 if w<0xc0000000 else 128+((w-0xc0000000)>>15)
        e=int(i>=128)
        h,b=bank[i]
        t=((w-base(i))<<e)-32768
        m=t*((h%65536)-65536)
        p=b+m+((b%256-m//65536)*t)//256
        assert p%16384==l<2048
        with localcontext() as ctx:
            ctx.prec=85
            x=Decimal((1<<23)+w%(1<<23))*(Decimal(2)**(e-23))
            val=(-x).exp()
            exp=next(b for b in range(-1,-10,-1) if val>=Decimal(2)**b)
            q=(h+p//16384-int(low))-((126+exp)<<23)
            assert abs(val*Decimal(2)**(23-exp)-q)<Decimal("0.4999999999999999999999")
        return i,(t+32768)//512
    j,lo,hi=D["single_witness"]
    assert validate(lo,1)[1]==validate(hi,0)[1]==j and lo[0]+1-hi[0]==D["single_width"]
    net=0;balance=[0]*128
    for k,j,i,d,lo,hi in D["negative_cycle_width_minus_one"]:
        assert validate(lo,1)==(i,j) and validate(hi,0)==(i,k)
        assert hi[0]-lo[0]-1+D["width"]-1==d
        balance[j]+=1;balance[k]-=1;net+=d
    assert not any(balance) and net<0
    degree=[0]*384
    for i,k,j,lo,hi in C["odd_cycle_at_width_minus_one"]:
        assert validate(lo,1)==(i,j) and validate(hi,0)==(k,j)
        assert lo[0]+1-hi[0]>=C["width"]
        degree[i]+=1;degree[k]+=1
    assert sum(degree)%4==2 and all(d%2==0 for d in degree)
    totals={m:[0,0,0] for m in ("single","color","dual")}
    for i,(h,b) in enumerate(bank):
        if not h:
            continue
        hh,bb=C["bank"][i]
        assert b%256==bb%256 and h%65536==hh%65536 and b+(h<<14)==bb+(hh<<14)
        t=np.arange(-32768,32768,1+(i>=128),dtype=np.int64)
        m=t*(h%65536-65536)
        p=b+m+((b%256-m//65536)*t)//256
        assert np.min(p+bb-b)>4096 and np.max(p+bb-b)<2**32-4096
        z=p%16384
        active=(z<2048)
        j=(t+32768)//512
        for name,(s,d) in {"single":(np.asarray(D["single"]),D["single_width"]),
              "color":(np.asarray(C["phase"]).reshape(2,128)[bb>>31],C["width"]),
              "dual":(D["row"][i]+np.asarray(D["phase"]),D["width"])}.items():
            A,B=samples[i,:,0],samples[i,:,2]
            assert np.all((A<0)|(A<s+d)) and np.all((B==2048)|(B>=s))
            v=z[active]-s[j[active]]
            counts=[int(np.sum(v<0)),int(np.sum(v>=d)),int(np.sum((v>=0)&(v<d)))]
            totals[name]=[a+b for a,b in zip(totals[name],counts)]
    for name,(a,b,c) in totals.items():
        assert a+b==sum(x[1] for x in H["totals"][name])
        assert c+163840==sum(x[2] for x in H["totals"][name])
    print(totals)
    dump("audit.json",{"axes":"rescue by decrement, rescue by keep, unresolved nonseam",
        "counts":totals,"negative_cycle_sum":net,"odd_cycle_length":sum(degree)//2,
        "python":sys.version,"system":platform.platform(),"cpu":platform.processor(),
        "time":datetime.now().astimezone().isoformat(),"dependencies":{n:sha((E/n).read_bytes()) for n in ("trial.py","synth.py","core.c","bank.bin")}})


if __name__=="__main__":
    main()
