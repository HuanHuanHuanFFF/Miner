"""How much of the package could these disjoint local wins possibly buy?"""
from collections import defaultdict
from importlib import util
from math import fsum,prod
from full import HERE,ROOT,L,M,S,load,pins,save,sha

ARCH=("rv32im","thumbv6m")
PINS={"payload-base/synth.py":"24f59e1fd35aa11e711ad0276d369a7016e02eab4bb66a7c60ad1bdfa6e23d0c",
      "phase-span/SHA256SUMS":"52978b28d707d3549eb67fb9e396e33752048907ab46bd5814976f5a1c58be02",
      "telescoping-axis/SHA256SUMS":"f0437ee36e49335e3919df32ae77c9e0f7da9edaea7a76c4ab4815659470f2fd",
      "hybrid-axis/target.json":"5df6c2713289f5972ea5ba2a48c62fded89d16f93687640bdbacb5e0b24b68ef"}


def adapters():
    for n,v in PINS.items():
        f=ROOT/n
        assert sha(f)==v
        if f.name=="SHA256SUMS":
            for r in f.read_text().splitlines():
                h,key=r.split(maxsplit=1)
                assert sha(f.parent/key)==h
    p=ROOT/"payload-base/synth.py"
    spec=util.spec_from_file_location("shared",p)
    env=util.module_from_spec(spec)
    spec.loader.exec_module(env)
    return env.helper("fused-coordinate/test.py").dev(),env.helper("central-budget/screen.py")


def terms(route,w,a,full,small,hybrid):
    def fee(bank,key):
        n=list(map(int,bank[key]))
        assert len(n)==1
        return n[0]
    if route=="tanh":
        stat=full["tanh"][(w%S-0x3bfe0000)//L]
        assert stat[0]==(w%S)&-L
        path=terms.tan[a]["fees"]
        return stat[1:4],fee(path,"hit"),fee(path,"miss")
    if route=="large":
        stat=full["exp"][(w-0xbf000000)//L]
        assert stat[0]==w&-L
        path=terms.exp[a]["costs"]
        return [0,stat[1]+stat[2],stat[3]],fee(path,"hit"),fee(path,"miss")
    i=(w-0xbd000000)//L
    if route=="hybrid":
        assert hybrid[i][0]==w&-L
        path=terms.hybrid[a]["paths"]
        return [0,*hybrid[i][1:3]],fee(path,"hit"),fee(path,"reject")
    u,no,hi,lo,both,_=small[i]
    assert u==w&-L
    if route=="high":
        path=terms.high[a]["costs"]
        return [0,no+lo,hi+both],fee(path,"exphit"),fee(path,"expmiss")
    assert route=="low"
    path=terms.low[a]["paths"]
    return [0,no+hi,lo+both],fee(path,"hit"),fee(path,"decline")


def run():
    pins()
    (dev,meta),m=adapters()
    doc=load("span-ledger/full.json")
    assert doc["core"]==sha("verify.c") and doc["script"]==sha("full.py")
    full=doc["rows"]
    small=load("telescoping-axis/host.json")["groups"]
    hybrid=load("hybrid-axis/host.json")["groups"]
    terms.tan=load("telescoping-activation/target.json")["objects"]
    terms.exp=load("carry-span/measure.json")["targets"]
    terms.low=load("telescoping-axis/target.json")["objects"]
    terms.high=load("phase-span/carry/target.json")["cases"]
    terms.hybrid=load("hybrid-axis/target.json")["objects"]
    choice={"tangent":{"tanh"},"span":{"large"},"small":{"high","low"},
            "all":{"high","low","tanh","large","hybrid"}}
    rates={}
    for a in ARCH:
        for f,name in ((0,"exp"),(2,"tanh")):
            lane=dev[a,f]
            strata=m.strata([(w,n) for w,(y,n) in lane.items()])
            mu=m.measure(strata,name,lambda f,s:None)
            values=[]
            bands=defaultdict(lambda:defaultdict(list))
            for j,(w,(_,old)) in enumerate(lane.items()):
                sign=w//S
                e=w%S//M-127
                weight=mu[j]
                base=weight*old
                values.append(base)
                alternatives=[]
                if f==0 and sign:
                    if -5<=e<=-2:
                        alternatives.extend(("high","low"))
                    if -1<=e<=2:
                        alternatives.append("large")
                    if -5<=e<=1:
                        alternatives.append("hybrid")
                elif f==2 and -7<=e<=-4:
                    alternatives.append("tanh")
                if not alternatives:
                    continue
                band=bands[f"{sign}:{e}"]
                band["base"].append(base)
                band["mass"].append(weight)
                for key in alternatives:
                    (o,d,y),p,q=terms(key,w,a,full,small,hybrid)
                    assert o+d+y==L
                    # Densest to least dense: for an optimistic placement, sort
                    # by increasing total fee. Give free bypass to the tanh fringe.
                    b=weight*((o*old+d*(q+old)+y*p)/L)
                    l,u=strata[j][4]
                    x=l
                    b[0]=0.
                    for fee,count in sorted(((p,y),(q+old,d),(old,o))):
                        z=x+(u-l)*count/L
                        b[0]+=m.density(name,sign,x,z)*fee
                        x=z
                    assert x==u
                    band[key].append(b)
            sums=[fsum(v) for v in zip(*values)]
            assert max(abs(x-y) for x,y in zip(sums,meta["targets"][a]["lanes"][name]["per_source"]["50"]))<4e-11
            entries={}
            for tag,v in bands.items():
                assert all(len(x)==64 for x in v.values())
                entries[tag]={k:[fsum(row) for row in zip(*x)] for k,x in v.items()}
            best={}
            for variant,allowed in choice.items():
                saved=[0.]*3
                table={}
                for key,d in entries.items():
                    labels=sorted({"base"}|allowed.intersection(d))
                    takes=[min(labels,key=lambda k:d[k][j]) for j in range(3)]
                    if takes!=["base"]*3:
                        table[key]=takes
                    for i,t in enumerate(takes):
                        saved[i]+=d["base"][i]-d[t][i]
                best[variant]={"prices":[x-y for x,y in zip(sums,saved)],"use":table}
            rates[a+"/"+name]={"base":sums,"cost":best,"bands":entries}
    result={}
    for label in choice:
        value=prod((v["cost"][label]["prices"][i]/v["base"][i])**(weight/6)
                   for v in rates.values() for i,weight in enumerate((.55,.30,.05)))
        result[label]={"free_dispatch_and_bytes":value,
                       "hypothetical_total_8k":value*prod(73728/(65536+n) for n in (18960,20500))**.25}
    # Maximal common added bytes without reversing the most generous composite gain.
    gain=result["all"]["free_dispatch_and_bytes"]
    n=0
    while gain*prod((1+(n+1)/(65536+z))**.25 for z in (18960,20500))<1:
        n+=1
    return {"driver":sha("ledger.py"),"census":sha("full.json"),"pins":PINS,
            "source":meta["raw_sha256"],"available_equal_added_bytes":n,
            "scenario":"Optimistic. Free switch by ISA, signed binade and group. Waive outer. Layer counts; old rate in each layer. Typical best endpoint arrangement. Hold sigma, Hard and tails.",
            "summary":result,"lanes":rates}


if __name__=="__main__":
    d=run()
    save("ledger.json",d)
    print(d["summary"],d["available_equal_added_bytes"])
    for n,v in d["lanes"].items():
        print(n,v["cost"]["all"])
