"""Cross-check the real anchor restriction and charge actual H*w entry and return paths."""
import json
import struct
from math import fsum,prod,isqrt
from det import HERE,ROOT,N,U,api,save,sha
from audit import Q,M,check

PARENT="2a89eb4cc6fc91ea469a7400083dbc6c65dc2ee8d031a8a2deaf76afd6b9774f"
S=1<<31
ARCH=("rv32im","thumbv6m")
FN=("exp","sigmoid","tanh")


def exclude_small(p):
    # All input and output exponent pieces, both tanh signs. In any
    # hit, H differs from the returned word (mod U) by at most 2^26.
    d=p.load("dispatch-residual/caps.json")
    count=0
    gap=U
    for r in d["rows"]:
        for part in r["parts"]:
            a,b=sorted(int(v,16) for v in part["rne"])
            if r["f"]=="tanh" and int(r["base"],16)>=S:
                a,b=a%S+S,b%S+S
            v=part["rate_floor_q128"]+part["spread_upper_q128"]
            extend=(1<<26)+61+((v+(1<<123)-1)>>123)
            lo,hi=a-extend,b+extend
            for q in (1,2,3):
                k=(q*lo)//U
                dist=min(q*lo-k*U,(k+1)*U-q*hi)
                assert dist>0,(r["f"],hex(a),q)
                gap=min(gap,dist//q)
                count+=1
    return [count,gap]


def upper(n,v,V,K,m,E):
    if n<=m:
        return n
    # All reduced winding denominators are >=4. No adjustment of H
    # beyond the signed rank range and no choice of G can recover q<4.
    def limit(q):
        den=Q*U
        top=m*(den+(n-1)*(q*(V-v)+E*Q)+q*E*Q)
        return (2*top+isqrt((8*top*den*E*Q)//(q*K)))//den
    start=limit(4)
    a,b=m,n+1
    while a+1<b:
        z=(a+b)//2
        d=min(n-1,(n-1)*m//(z-m))
        if d<4 or z>max(start,limit(d)):
            b=z
        else:
            a=z
    return a


def prices(doc):
    assert doc["trace"]==sha("trace.bin") and doc["probe"]==sha("front.c") and doc["driver"]==sha("front.py")
    assert sha(ROOT/"packed-front/full.json")==PARENT
    p=api().load("terminal-shift/screen.py").helper()
    dev,meta=p.helper("fused-coordinate/test.py").dev()
    m=p.helper("central-budget/screen.py")
    trace=iter(struct.iter_unpack("<IIIBB",(HERE/"trace.bin").read_bytes()))
    lanes=[]
    fees={}
    sizes=[0,0]
    for f,name in enumerate(FN):
        for j,arch in enumerate(ARCH):
            key=arch+"-"+name
            obj=doc["targets"][key]
            assert obj["asm"]==sha(key+".s")
            sizes[j]+=obj["alloc"]
            hit,miss=[int(next(iter(obj["paths"][k]))) for k in ("hit","miss")]
            assert all(len(obj["paths"][k])==1 for k in ("hit","miss"))
            lane=dev[arch,f]
            ws=sorted(lane)
            strata=m.strata([(w,lane[w][1]) for w in ws])
            mu=m.measure(strata,name,lambda f,s:None)
            base,active,full,probe=[],[],[],[]
            groups={}
            for i,w in enumerate(ws):
                raw,inj,y,c,prior=next(trace)
                live=(102,103,115)[f]<=w%S//M<(134,134,131)[f]
                assert raw==w and (y==lane[w][0] or live and y==0x80000001)
                old=lane[w][1]
                base.append(mu[i]*old)
                active.append(mu[i]*live)
                full.append(mu[i]*(hit if live else c))
                probe.append(mu[i]*(c+(old+1 if y==0x80000001 else 0)))
                if 122<=w%S//M<131:
                    k=(min(2*f+w//S,4),w%S//N*N,w//S)
                    groups.setdefault(k,[]).append([old,*strata[i][4]])
            assert len(groups)==144 and all(len(v)==8 for v in groups.values())
            means=[list(map(fsum,zip(*v))) for v in (base,active,full,probe)]
            assert max(abs(x-y) for x,y in zip(means[0],meta["targets"][arch]["lanes"][name]["per_source"]["50"]))<4e-11
            fees[key]={"means":means,"path":[hit,miss]}
            lanes.append((name,means,miss-hit+1,groups))
    assert next(trace,None) is None
    def ratio(caps,probe=False):
        rows=[]
        for name,(base,live,allhit,nominal),shift,groups in lanes:
            cost=(nominal if probe else allhit).copy()
            if caps is not None:
                for (g,w,sign),data in groups.items():
                    r=caps[g,w]/N
                    diff=min(a for a,_,_ in data)+shift
                    assert diff>0
                    l,h=data[0][1],data[-1][2]
                    cost[0]+=diff*m.density(name,sign,h-(h-l)*r,h)
                    cost[1]+=diff*r/(8*78)
                    cost[2]+=diff*r/(8*512)
            rows.append((base,cost,live))
        def score(extra,bytes_):
            time=prod(((y+extra*z)/x)**(w/6) for row in rows
                      for x,y,z,w in zip(*row,(.55,.30,.05)))
            return time*prod((65536+x)/(65536+y) for x,y in zip(bytes_,(18960,20500)))**.25
        return {tag:[score(i,bytes_) for i in range(10)] for tag,bytes_ in (
            ("front",sizes),("8K",[8192,8192]),("old",[18960,20500]))}
    return {"bytes":sizes,"lanes":fees,"raw":meta["raw_sha256"],"probe":ratio(None,True),"allhit":ratio(None)},ratio


def main():
    doc=json.loads((HERE/"front.json").read_bytes())
    prior=json.loads((HERE/"refine.json").read_bytes())
    assert sha("refine.py")==prior["driver"]
    result,ratio=prices(doc)
    result["exclusions"]=exclude_small(api())
    print("anchors",doc["quarter"],result["exclusions"],result["bytes"])
    print("external sample",result["probe"]["8K"])
    result["tests"]={}
    for width in (61,2):
        for m in (1024,2048,4096,8192,16384):
            misses={}
            rows=[]
            for ix,(g,w,cells) in enumerate(prior["rows"]):
                hits=[]
                for cell in cells:
                    h=upper(*cell,m,width)
                    check(*cell,h+1,m,width,True,lambda q:q>=4)
                    hits.append(h)
                rows.append(hits)
                misses[g,w]=N-sum(hits)
            n=sum(c*(1+(g==4)) for (g,w),c in misses.items())
            rates=ratio(misses)
            result["tests"][f"{width}/{m}"]={"caps":rows,"miss":n,"ratio":rates}
            print(width,m,n,[round(rates["8K"][i],6) for i in (0,3,4,5,6)])
    result.update(driver=sha("tied.py"),audit=sha("audit.py"),front=sha("front.json"),source=sha("refine.json"))
    save("tied.json",result)


if __name__=="__main__":
    main()
