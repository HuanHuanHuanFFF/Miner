"""Exhaust independent sets under the expanded-expression two-path criterion."""
from collections import Counter
import gzip
import json
from math import gcd
from path import CASES
from screen import HERE,STEP,K,TRIPLES,digest,sha,save


def check():
    d=json.loads((HERE/"paths.json").read_bytes())
    assert d["driver"]==sha("path.py") and d["parent"]==sha("screen.json") and d["price"]==sha("price.py")
    assert d["audit"]==sha("audit.json") and d["stored"]==sha("paths.jsonl.gz")
    raw=gzip.decompress((HERE/"paths.jsonl.gz").read_bytes())
    assert digest(raw)==d["plain"] and list(map(tuple,d["order"]))==list(CASES)
    original=gzip.decompress((HERE/"determinants.jsonl.gz").read_bytes())
    assert digest(original)==json.loads((HERE/"screen.json").read_bytes())["plain"]
    # Incidence by all 16-bit masks; one bit per subset, byte order little-endian.
    incidence=[int.from_bytes(bytes([sum(1<<j for j in range(8) if (8*i+j)>>b&1) for i in range(8192)]),"little")
               for b in range(16)]
    banned=[incidence[i]&incidence[j]&incidence[k] for i,j,k,*_ in TRIPLES]
    big=[int.from_bytes(bytes([sum(1<<j for j in range(8) if (8*i+j).bit_count()>h) for i in range(8192)]),"little")
         for h in range(17)]
    tested={}
    totals=[[0,0] for _ in CASES]
    used=0
    for src,record in zip(map(json.loads,original.splitlines()),map(json.loads,raw.splitlines()),strict=True):
        g,w,ps,_=src
        assert [g,w]==record[:2]
        for nodes,sol in zip(zip(*ps),record[2],strict=True):
            masks=[[0,0] for _ in CASES]
            for num,(i,j,k,r,l,q) in enumerate(TRIPLES):
                col=[nodes[x] for x in (i,j,k)]
                if any(t[2] is None for t in col):
                    continue
                x,y,v=zip(*col)
                a,b=sorted(r*c[0]+l*c[2]-q*c[1] for c in (x,y))
                error=r*v[0]+q*v[1]+l*v[2]
                stride=gcd((j-i)<<16,(k-j)<<16)
                power=(stride&-stride).bit_length()-1
                periods={}
                for h,(p1,p2) in enumerate(CASES):
                    if p1>power:
                        continue
                    m=K*min(2**(32-p1),2**(2*power-p2))
                    if m not in periods:
                        periods[m]=[((a-error-q*z*K-1)//m==(b+error+q*z*K)//m) for z in (61,2)]
                    for l0,conflict in enumerate(periods[m]):
                        if conflict:
                            masks[h][l0]|=1<<num
            for h,(mask,pick) in enumerate(zip(masks,sol,strict=True)):
                for j,(edges,subset) in enumerate(zip(mask,pick,strict=True)):
                    if (edges,subset) not in tested:
                        more=big[subset.bit_count()]
                        good=1<<subset
                        e=edges
                        while e:
                            bit=e&-e
                            hit=banned[bit.bit_length()-1]
                            assert not hit&good
                            more&=~hit
                            e-=bit
                        assert not more
                        tested[edges,subset]=True
                    totals[h][j]+=(16-subset.bit_count())*STEP*(1+(g==4))
                    used+=1
    assert used==360*4*len(CASES)*2
    assert totals==[d["rates"][f"{p}/{q}"]["total"] for p,q in CASES]
    return {"driver":sha("replay.py"),"source":sha("paths.json"),"sets":65536,
            "optima":used,"distinct":len(tested),"totals":totals}


if __name__=="__main__":
    d=check()
    save("replay.json",d)
    print(d["optima"],d["distinct"],d["totals"])
