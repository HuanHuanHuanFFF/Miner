"""Volume pricing for the numerical transfer, plus exact room in H."""
from fractions import Fraction as F
from collections import Counter
import probe as p
import full as g

def capacity():
    ret={}
    for f,name in enumerate(p.FN):
        a,b=g.DOM[f]
        bins=Counter()
        worst=(p.U,)
        for j in range((b-a)*16):
            w=a*p.M+(j//2)*g.N+(j%2)*p.S
            l,h=sorted(g.rank(f,x) for x in (w,w+g.N-1))
            # Need [-S,S-1] to contain [l-32H,h+2-32H].
            left=-((p.S-3-h)//32)
            right=(p.S+l)//32
            length=right-left+1
            bits=length.bit_length()-1
            assert (1<<bits)<=length<2<<bits
            assert -p.S<=l-32*right and h+2-32*left<p.S
            for code in (0,1,(1<<bits)-1):
                word=left+((code-left)% (1<<bits))
                assert left<=word<=right and (word%p.U)%(1<<bits)==code
            worst=min(worst,(length,j,w,l,h,left,right))
            bins[bits]+=1
        ret[name]={"bits":dict(bins),"worst":worst}
    return ret

def main():
    receipt=(p.HERE/"receipt.json").read_bytes()
    doc=p.json.loads(receipt)
    trace=(p.HERE/"fees.bin").read_bytes()
    counts=(p.HERE/"counts.le").read_bytes()
    assert doc["trace"]==p.sha(trace) and doc["census"]==p.sha(counts)
    it=iter(p.struct.iter_unpack("<BB",trace))
    dev=p.t.history()
    cases={}
    for mode in p.MODES:
        scenario={k:[] for k in ("sample","volume","free","waive","waive_old")}
        sizes=[]
        for ti,arch in enumerate(p.ARCH):
            target=doc["targets"][mode+"/"+arch]
            sizes.append(target["alloc"])
            for f,name in enumerate(p.FN):
                a={k:[[0,0] for _ in range(3)] for k in scenario}
                for w,(_,rv,arm) in sorted(dev[name].items()):
                    raw,hit=next(it)
                    prior=(rv,arm)[ti]
                    inside=p.BASE<=w%p.S<p.BASE+3*p.M
                    paid=raw+(0 if hit else 1+prior)
                    prices={"sample":paid}
                    if inside:
                        index=384*f+2*((w%p.S-p.BASE)>>17)+w//p.S
                        yes=p.struct.unpack_from("<I",counts,index*4)[0]
                        # Use least fees where a control has multiple paths.
                        active=min(map(int,target["fees"][name+"/hit"]))
                        miss=min(map(int,target["fees"][name+"/reject"]))
                        prices["volume"]=F(yes*active+(131072-yes)*(miss+prior+1),131072)
                        prices["free"]=active
                        prices["waive"]=active-(14-ti)
                        prices["waive_old"]=min(active-(14-ti),prior)
                    else:
                        prices.update(volume=paid,free=prior,waive=prior,waive_old=prior)
                    for j,z in enumerate(p.t.weights.weight(w,name)):
                        mass=round(z*g.SCALE)
                        for k,cost in prices.items():
                            a[k][j][0]+=prior*mass
                            a[k][j][1]+=cost*mass
                for k in scenario:
                    scenario[k].append(a[k])
        cases[mode]={k:g.ratio(([s+x for s,x in zip(sizes,g.OLD)] if k in ("sample","volume")
                             else [8192]*2),g.OLD,groups)[0] for k,groups in scenario.items()}
    assert next(it,None) is None
    result={"script":p.sha(p.Path(__file__).read_bytes()),"receipt":p.sha(receipt),
            "source":p.sha((p.HERE/"full.py").read_bytes()),"packed_bits":capacity(),"costs":cases}
    p.save("price.json",(p.json.dumps(result,indent=1)+"\n").encode())
    print(result)

if __name__=="__main__":
    main()
