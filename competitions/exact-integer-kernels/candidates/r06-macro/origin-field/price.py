"""Published development costs, plus exact probe coverage in every active stratum."""
import json
from design import HERE,PRE,ARCH,FN,M,T,S,BASE,sha,save
import price as adapter


def run():
    assert adapter.HERE==PRE
    adapter.HERE,adapter.sha=HERE,sha
    out=adapter.run()
    h=json.loads((HERE/"host.json").read_bytes())
    t=json.loads((HERE/"target.json").read_bytes())
    d,_=adapter.history()
    for arch in ARCH:
        fees=t["objects"][arch]["fees"]
        for f,name in enumerate(FN):
            lane=out["lanes"][arch+"/"+name]
            hit,miss=[int(next(iter(fees[name+":"+key]))) for key in ("hit","reject")]
            assert all(len(fees[name+":"+key])==1 for key in ("hit","reject"))
            signs=[]
            for sg in (0,1):
                ct=h["hit_counts"][2*f+sg]
                n=0
                old_total=new_total=0
                for w,(_,old) in d[arch,f].items():
                    z=w-BASE-S*sg
                    if not 0<=z<M:
                        continue
                    i=z//(4*T)
                    yes=ct[2*i]+ct[2*i+1]
                    old_total+=4*T*old
                    new_total+=yes*hit+(4*T-yes)*(miss+old)
                    n+=4*T
                assert n==M
                signs.append({"words":n,"old":old_total/n,"new":new_total/n})
            lane["natural_coverage_old_constant_per_stratum"]=signs
            print(arch,name,signs)
    return out


if __name__=="__main__":
    save("price.json",run())
