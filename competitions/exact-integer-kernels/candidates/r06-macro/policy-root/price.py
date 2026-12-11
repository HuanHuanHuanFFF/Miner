"""Exact integer optimizer over pairs of target fees; same C tree on both."""
import itertools,math
import tree as q
from run import save

SCALE=1<<64
POWERS=(11,6,1)
OLD=(18960,20500)

def table():
    manifest=q.json.loads((q.HERE/"result.json").read_bytes())
    assert manifest["tree"]==q.sha((q.HERE/"tree.py").read_bytes())
    trace=(q.HERE/"fees.u8").read_bytes()
    assert q.sha(trace)==manifest["trace"]
    data=q.history()
    cur=iter(trace)
    g={}
    for f in q.FN:
        words=sorted(data[f])
        masses=[[round(x*SCALE) for x in q.weights.weight(w,f)] for w in words]
        assert all(abs(sum(a)-SCALE)<SCALE//10**12 for a in zip(*masses))
        for v in q.VAR:
            flags=[q.classify(w,f,v)[0] for w in words]
            for t,arch in enumerate(q.ARCH):
                tag=f+"/"+v+"/"+arch
                size=manifest["targets"][tag]["alloc"]
                # prefix includes return and shoulder body proxy. Work body is extra.
                a=[[0]*5 for _ in POWERS]
                for w,ms,r in zip(words,masses,flags):
                    old,probe=data[f][w][1+t],next(cur)
                    for k,p in enumerate(ms):
                        a[k][0]+=p*old
                        a[k][1]+=p*(probe+(1+old if r=="shoulder" else 0))
                        a[k][2]+=p*(r=="work")
                        a[k][3]+=p*(old+1)*(r=="work")
                        a[k][4]+=p*(r=="shoulder")
                g[f,v,t]=(size,a)
    assert next(cur,None) is None
    return g

def solve(g,reserve,body,refine=(0,1),mode="all",attach=False):
    """Mean cost per work stratum <= body + p*(1+old)."""
    num,den=refine
    options={}
    for f in q.FN:
        rows=[]
        for v in q.VAR:
            if mode=="all" and v=="center" or mode=="center" and v!="center":
                continue
            sz=[];val=1;old=1;avg=[]
            for t in (0,1):
                size,arr=g[f,v,t]
                sz.append(size)
                for power,(base,prefix,live,slow,_) in zip(POWERS,arr):
                    cost=den*(prefix+body[t]*live)+num*slow
                    val*=cost**power
                    old*=(base*den)**power
                    avg.append(round(cost/(den*SCALE),5))
            rows.append((v,sz,val,old,avg))
        options[f]=rows
    best=None
    for plan in itertools.product(*options.values()):
        new=math.prod(x[2] for x in plan)
        prev=math.prod(x[3] for x in plan)
        sizes=[sum(x[1][t] for x in plan)+reserve+(OLD[t] if attach else 0) for t in (0,1)]
        for t in (0,1):
            new*=(65536+sizes[t])**30
            prev*=(65536+OLD[t])**30
        # All policy denominators are identical; this also checks the assumption.
        if best is not None:
            assert best[1]==prev
        if best is None or new<best[0]:
            best=(new,prev,plan,sizes)
    new,prev,plan,sizes=best
    ok=10**120*new<=9**120*prev
    return {"ratio":(new/prev)**(1/120),"pass":ok,"body":body,
            "tree":[a[0] for a in plan],"bytes":sizes,
            "means":[a[4] for a in plan]}

def boundary(g,reserve,mode,p,delta=6,attach=False):
    a,b=-1,64
    def attempt(t):
        return solve(g,reserve,(t,t+delta),p,mode,attach)
    assert not attempt(b)["pass"]
    while b-a>1:
        m=(a+b)//2
        if attempt(m)["pass"]:
            a=m
        else:
            b=m
    return [attempt(a) if a>=0 else None,attempt(b)]

def main():
    g=table()
    cases={}
    for mode in ("all","center"):
        for n in (4096,8192,16384):
            for rate in (0,1,2):
                tag=f"{mode}/{n}/{rate}_32"
                cases[tag]=boundary(g,n,mode,(rate,32))
        cases[f"{mode}/8192/equal"]=boundary(g,8192,mode,(1,32),delta=0)
        cases[f"{mode}/8192/plus_old"]=boundary(g,8192,mode,(1,32),attach=True)
    for tag,pair in cases.items():
        print(tag,[(x["body"],round(x["ratio"],6),x["tree"]) if x else None for x in pair])
    scenarios={}
    for tag,rate,body in (("oldonly",32,(0,0)),("new20",1,(20,26)),
                         ("new18",1,(18,24)),("new16",1,(16,22))):
        scenarios[tag]=solve(g,0 if tag=="oldonly" else 8192,body,(rate,32),"all",tag=="oldonly")
    print(scenarios)
    out={"source":q.sha(q.Path(__file__).read_bytes()),"replay":q.sha((q.HERE/"result.json").read_bytes()),
         "prior":OLD,"scale":SCALE,"public":q.tool.t.HASH["history"],
         "cases":cases,"scenarios":scenarios,
         "cells":{"/".join((f,v,q.ARCH[t])):a for (f,v,t),a in g.items()}}
    save("price.json",(q.json.dumps(out,separators=(",",":"))+"\n").encode())

if __name__=="__main__":
    main()
