"""Audit the frozen cells, ELF instructions, and costs by sign, without refitting."""
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
import gzip
import json
import re
import struct

from synth import HERE,START,S,Q,N,FN,ARCH,sha,digest,helper,save
from machine import ir
from price import run as cost


def box(g,a):
    with localcontext() as ctx:
        ctx.prec=96
        v=Decimal(a)/Decimal(1<<23)
        if g==4:
            v*=2
        if g in (1,2):
            v=-v
        assert F(abs(v))==F(a,1<<23)*(1+(g==4))
        u=v.exp()
        f=(lambda x:x) if g<2 else (lambda x:1/(1+x)) if g<4 else (lambda x:(x-1)/(x+1))
        return sorted(f(F(z)) for z in (u.next_minus(),u.next_plus()))


def coefficients(g,x):
    # Power-series division: 1/(1+exp(+-x)) or 1-2/(1+exp(2x)).
    r=F((1,-1,-1,1,2)[g],32)
    a=[(1+x)/(1-x) if g==4 else (1-x)/x if g>=2 else x]
    for i in range(1,5):
        a.append(a[-1]*r/i)
    if g<2:
        return a
    a[0]+=1
    b=[1/a[0]]
    for i in range(1,5):
        b.append(-sum(a[k]*b[i-k] for k in range(1,i+1))/a[0])
    return [1-2*b[0],*(-2*v for v in b[1:])] if g==4 else b


def bank(d):
    binary=(HERE/"bank.bin").read_bytes()
    cells=list(struct.iter_unpack("<IIii",binary))
    items=re.findall(r"\{(\d+)u,(\d+)u,(-?\d+),(-?\d+)\}",(HERE/"bank.inc").read_text())
    assert len(cells)==len(items)==192 and cells==[tuple(map(int,x)) for x in items]
    assert sorted(r["index"] for r in d["rows"])==list(range(192))
    seam=[]
    for r in d["rows"]:
        w=int(r["w"],16)
        f=FN.index(r["fn"])
        g=min(2*f+(w>>31),4)
        a=(1<<23)+(w&0x7fffff)
        assert w%N==0 and START<=w%S<START+(1<<23)
        assert r["index"]==f*64+(15 ^ (w>>31)<<5 ^ ((w>>18)&31) ^ 32)
        cell=cells[r["index"]]
        l,h=min(box(g,a)+box(g,a+N-1)),max(box(g,a)+box(g,a+N-1))
        e,j=r["out"]
        assert F(2)**e<l<F(2)**(e+1) and F(2)**j<h<F(2)**(j+1)
        if e!=j:
            assert not any(cell) and r["reason"]=="seam"
            seam.append([FN[f],r["w"]])
            continue
        H,c0,c1,c2=cell
        c3=((H+32768)&65535)-32768
        base=((e+126)<<23)+((w&S) if f==2 else 0)
        scale=1<<(31-e)
        ideal0=c0-136+256*(H-base)
        for mid in box(g,a+N//2):
            T=[scale*v for v in coefficients(g,mid)]
            assert [ideal0,c1,c2,c3]==[round(v) for v in (T[0]-T[4]/128,T[1],T[2]+T[4]/4,T[3])]
        # Check propagated widths, including both low-only intermediate products.
        vmax=abs(c2)+(abs(c3)+1)//2+2
        umax=abs(c1)+(vmax+1)//2+2
        assert max(vmax,umax)<S
        half=N//2
        assert max((max(vmax,umax)+16383)//16384,16383)*half<S
        assert abs(c3)*16384<S and umax//2+4 < min(c0,Q-c0)
        assert 0<r["full_millitick"]<=4019 and 0<r["split_millitick"]<=5661
    return binary,cells,seam


def check_arithmetic(f,w,cells):
    if ((w>>23)&255)!=127:
        return [0,0]
    h,b,l,c=cells[64*f+(((w^(w<<8))>>26)&63)]
    d=((h+32768)&65535)-32768
    t=w%N-N//2
    def cut(x):
        q,r=divmod(x,16384)
        return q*t//16 + r*t//N
    u=b+t*(l+t*(c+t*d//N)//N)//N
    v=b+cut(l+cut(c+(t//8)*d//32768))
    assert 0<=min(u,v)<=max(u,v)<Q
    return [0 if z%256<16 else h+z//256 for z in (u,v)]


def sections(obj):
    head=struct.unpack_from("<16sHHIIIIIHHHHHH",obj)
    sh=[struct.unpack_from("<10I",obj,head[6]+i*head[11]) for i in range(head[12])]
    st=sh[head[13]]
    names=obj[st[4]:st[4]+st[5]]
    return {names[h[0]:].split(b"\0")[0].decode():h[5] for h in sh if h[2]&2 and h[5]}


def replay():
    load=lambda k:json.loads((HERE/(k+".json")).read_bytes())
    d,h,t,p=map(load,("design","host","target","price"))
    assert all(sha(n)==v for n,v in h["sources"].items())
    assert all(sha(n)==d[k] for n,k in (("PLAN.md","freeze"),("bank.inc","inc"),
                                        ("bank.bin","table"),("synth.py","generator")))
    tab,cells,seams=bank(d)
    assert json.loads(json.dumps(cost()))==p
    host=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    trace=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert digest(host)==h["raw"] and digest(trace)==t["plain"]
    calls=list(map(json.loads,trace.splitlines()))
    assert len(calls)==len({tuple(r[:2]) for r in calls})==h["words"]
    for saved,v in zip(map(json.loads,host.splitlines()),calls,strict=True):
        assert saved==v[:6] and v[4:6]==check_arithmetic(*v[:2],cells)
        assert all(x in (0,v[3]) for x in v[4:6])
    assert list(map(sum,zip(*h["per_row"].values())))==h["totals"]
    assert sum(h["totals"])==h["enumerated"]
    controls,_=helper("fused-coordinate/test.py").dev()
    probe,isa,pins=helper("fused-coordinate/target.py").binding()
    assert pins==t["helpers"]
    prices={}
    alloc={}
    for j,arch in enumerate(ARCH):
        ev=getattr(isa,probe.ARCH[arch][3])
        for k,label in enumerate(("full","split")):
            name=label+"-"+arch
            obj=(HERE/(name+".elf")).read_bytes()
            rec=t["objects"][name]
            assert digest(ir(arch,k,tab).encode())==rec["ir"]
            assert all(sha(n)==z for n,z in rec["files"].items())
            alloc[name]=sections(obj)
            assert alloc[name][".rodata"]==3072 and obj.count(tab)==1
            entries=[isa.image(obj,fn+"_p")[:2] for fn in FN]
            by={}
            for f,w,dev,y,x,z,*rates in calls:
                out,fee=ev(*entries[f],(w,0))
                assert out==(x,z)[k] and fee==rates[2*j+k]
                if not dev or ((w>>23)&255)!=127:
                    continue
                oldref,n=controls[arch,f][w]
                assert oldref==y
                q=by.setdefault(FN[f]+("-" if w&S else "+"),Counter())
                q["words"]+=1
                q["old"]+=n
                q["attempt_and_deferred_old"]+=fee+(0 if out else n)
                if out:
                    q["hit"]+=1
                    q["old_on_hit"]+=n
                    q["new_on_hit"]+=fee
                    q["faster"]+=int(fee<n)
                else:
                    q["seam" if [FN[f],f"{w-w%N:08x}"] in seams else "guard"]+=1
            assert len(by)==6 and all(v["words"]==64 for v in by.values())
            prices[name]=by
    return {"driver":sha("audit.py"),"receipts":{n:sha(n+".json") for n in
            ("design","host","target","price")},"seam_rows":seams,"alloc":alloc,
            "physical_replays":4*len(calls),"price_by_sign":prices}


if __name__=="__main__":
    d=replay()
    save("audit.json",d)
    print(d["seam_rows"],d["alloc"],d["physical_replays"])
    print({k:dict(r) for k,r in d["price_by_sign"]["full-rv32im"].items() if k.startswith("exp")})
