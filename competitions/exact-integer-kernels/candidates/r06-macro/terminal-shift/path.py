"""The union of two arithmetic paths controls a whole residue-class determinant."""
from collections import Counter
import gzip
import json
from math import gcd

from screen import HERE,STEP,K,TRIPLES,digest,sha,save,largest,dist
from price import run

CASES=((16,16),(16,20),(16,23),(16,25),(17,17),(17,20),(17,23),(18,18),(18,22),(18,25))
DEPTHS=[15+(gcd(y-x,z-y)&-gcd(y-x,z-y)).bit_length() for x,y,z,*_ in TRIPLES]


def edges(nodes):
    result=[[0,0] for q in CASES]
    for j,(i,m,k,b,a,n) in enumerate(TRIPLES):
        x,y,z=nodes[i],nodes[m],nodes[k]
        if any(t[2] is None for t in (x,y,z)):
            continue
        margin=x[2]*b+y[2]*n+z[2]*a
        va=x[0]*b-y[0]*n+z[0]*a
        vb=x[1]*b-y[1]*n+z[1]*a
        l,r=min(va,vb)-margin,max(va,vb)+margin
        h=DEPTHS[j]
        for idx,(d1,d2) in enumerate(CASES):
            if h<d1:
                continue
            power=min(32-d1,2*h-d2)
            distance=dist(l,r,(1<<power)*K)
            if distance>2*K*n:
                result[idx][1]|=1<<j
                if distance>61*K*n:
                    result[idx][0]|=1<<j
    return result


def solve():
    s=json.loads((HERE/"screen.json").read_bytes())
    assert sha("determinants.jsonl.gz")==s["proofs"]
    raw=gzip.decompress((HERE/"determinants.jsonl.gz").read_bytes())
    assert digest(raw)==s["plain"]
    caps=[[] for k in CASES]
    stored=[]
    solved={0:65535}
    for g,w,ps,_ in map(json.loads,raw.splitlines()):
        loss=[[0,0] for k in CASES]
        groups=[]
        for nodes in zip(*ps):
            masks=edges(nodes)
            cliques=[]
            for j,pair in enumerate(masks):
                good=[]
                for k,mask in enumerate(pair):
                    if mask not in solved:
                        solved[mask]=largest(mask)
                    h=solved[mask]
                    good.append(h)
                    loss[j][k]+=STEP*(16-h.bit_count())
                cliques.append(good)
            groups.append(cliques)
        stored.append([g,w,groups])
        for i,row in enumerate(caps):
            row.append([g,w,*loss[i]])
    rates={}
    for i,(a,b) in enumerate(CASES):
        total=[sum(r[k]*(1+(r[0]==4)) for r in caps[i]) for k in (2,3)]
        fees=run(caps[i])["prices"]
        rates[f"{a}/{b}"]={"total":total,"cost":{k:v for k,v in fees.items() if k.split("/")[0]!="ideal"}}
        print(a,b,total,[round(v,6) for v in fees["guard/8K"].values()],flush=True)
    raw="".join(json.dumps(t,separators=(",",":"))+"\n" for t in stored).encode()
    (HERE/"paths.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("path.py"),"price":sha("price.py"),"parent":sha("screen.json"),"audit":sha("audit.json"),
            "order":CASES,"rates":rates,"solved":len(solved),"stored":sha("paths.jsonl.gz"),"plain":digest(raw)}


if __name__=="__main__":
    save("paths.json",solve())
