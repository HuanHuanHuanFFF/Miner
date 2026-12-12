"""Scalar cofactor check. One Python integer indexes every subset of the 16 addresses."""
from itertools import combinations
from math import prod,gcd
import lift as p

def checks():
    for length in (3,4):
        for xx in combinations(range(16),length):
            ww=[(-1)**j*prod(b-a for a,b in combinations(xx[:j]+xx[j+1:],2))
                for j in range(length)]
            norm=gcd(*ww)
            ww=[w//norm for w in ww]
            moments=[sum(w*t**d for w,t in zip(ww,xx)) for d in range(5)]
            assert not any(moments[:length-1])
            periods=[gcd(65536,128*moments[2],2048*moments[3],16384*moments[4]),
                     gcd(65536,64*moments[2],512*moments[3],4096*moments[4]),
                     gcd(65536,moments[2])]
            radius=61*4096*sum(max(w,0) for w in ww)
            mods=[n*4096 for n in periods]
            if max(mods)>2*radius:
                yield xx,ww,mods,radius

def main():
    file=(p.HERE/"result.json").read_bytes()
    doc=p.json.loads(file)
    assert p.sha((p.HERE/"lift.py").read_bytes())==doc["driver"]
    rows,points=p.source()
    assert doc["keys"]==[list(r) for r in rows]
    keys=("25","26","degree2")
    allsets=(1<<65536)-1
    single=[(allsets//((1<<(2<<i))-1))*(((1<<(1<<i))-1)<<(1<<i)) for i in range(16)]
    by=[bytearray(8192) for i in range(17)]
    for v in range(65536):
        by[v.bit_count()][v>>3]|=1<<(v&7)
    by=[int.from_bytes(a,"little") for a in by]
    forbidden=[]
    for x,w,mods,err in checks():
        hit=allsets
        for i in x:
            hit&=single[i]
        forbidden.append((tuple(zip(x,w)),mods,err,hit))
    stats=[0]*3
    example=None
    for i,ps in enumerate(points):
        valid=[allsets]*3
        for terms,mods,r,bits in forbidden:
            l=h=0
            for j,w in terms:
                a,b,e=ps[j]
                if e is None:
                    break
                l+=a*w
                h+=b*w
                r+=abs(w)*e
            else:
                a,b=min(l,h)-r,max(l,h)+r
                for k,mod in enumerate(mods):
                    if a//mod==b//mod and a%mod:
                        valid[k]&=~bits
                        stats[k]+=1
                        if example is None and k==0 and len(terms)==4:
                            example=[rows[i//4],i%4,terms,a,b,mod]
        for key,x in zip(keys,valid):
            actual=next(q for q in range(16,-1,-1) if by[q]&x)
            assert actual==doc["cases"][key]["allowed"][i]
    for key,v in zip(keys,stats):
        assert sum(doc["cases"][key]["counts"].values())==v
    out={"result":p.sha(file),"script":p.sha(p.Path(__file__).read_bytes()),
         "cases":keys,"edge_counts":stats,"checks":3*len(points),"example":example}
    b=(p.json.dumps(out,indent=1)+"\n").encode()
    if "--emit" in p.sys.argv:
        (p.HERE/"audit.json").write_bytes(b)
    else:
        assert b==(p.HERE/"audit.json").read_bytes()
    print(out)

if __name__=="__main__":
    main()
