"""Add the refinement to the frozen companion IR in memory. No external writes."""
import sys,inspect,gzip,struct,json,math
from collections import Counter,defaultdict
from decimal import Decimal,localcontext
from lift import H,OLD,bank,rows,signed,sha
sys.path.insert(0,str(OLD))
import target

doc=json.loads((H/"report.json").read_bytes())
assert sha((H/"probe.c").read_bytes())==doc["source"]


def companion(tgt):
    src=inspect.getsource(target.ir).split("    p=add(d,hi")[0]
    src+='''
    mid=add(a,hi(x,l))
    p=add(d,hi(x,mid))
    hit=op("icmp ne",mask(p,30),0)
    guess=add(rs(p,5),0x39800000)
    code.extend([f"  br i1 {hit}, label %good, label %cold","good:",f"  ret i32 {guess}","cold:"])
    seam=op("icmp eq",p,0)
    code.extend([f"  br i1 {seam}, label %miss, label %lift","lift:"])
    f=op("xor",mul(x,l),-2147483648)
    outer=rs(mul(x,mid),18)
    inner=ar(hi(x,f),18)
    carry=sh(op("sub",mask(p,1),1),14)
    residual=add(add(outer,inner),carry)
    t=op("sub",mask(z,65535),32768)
    pos=mul(rs(z,16),6)
    def coef(j):
        off=add(pos,j)
        addr=put(f"getelementptr inbounds i16, ptr @patch, i32 {off}")
        raw=put(f"load i16, ptr {addr}, align 2")
        ext="zext" if j==5 else "sext"
        return put(f"{ext} i16 {raw} to i32")
    v=coef(3)
    for slot in [2,1,0]:
        v=add(coef(slot),ar(mul(t,v),15))
    s=op("sub",add(residual,ar(mul(t,v),15)),coef(4))
    unclear=op("icmp ult",s,coef(5))
    code.extend([f"  br i1 {unclear}, label %miss, label %done","done:"])
    ans=op("sub",guess,rs(s,31))
    code.extend([f"  ret i32 {ans}","miss:","  ret i32 1","out:","  ret i32 0","}"])
    return chr(10).join(code)+chr(10)
'''
    local={}
    exec(src,vars(target),local)
    extra=", ".join(f"i16 {v}" for r in doc["coeffs"] for v in r)
    return "@patch = internal constant [3072 x i16] ["+extra+"], align 2\n"+local["ir"](tgt,bank)


def compute(w):
    z=w-0xbf000000
    if not 0<=z<1<<25:
        return 0,"out",0
    j=z>>16;b,a,c=rows[j]
    x=signed(z<<10)
    l=signed(b-b%256*z)
    mid=signed(a+(x*l>>32))
    p=(c+(x*mid>>32))%2**32
    y=0x39800000+(p>>5)
    if p&30:
        return y,"hot",0
    if p==0:
        return 1,"seam",0
    t=z%65536-32768
    raw=(p%2-1)*16384+(x*mid%2**32>>18)+(x*(x*l%2**32-2**31)>>50)
    a,b,c,v,cut,width=doc["coeffs"][j]
    for add in [c,b,a,raw]:
        v=add+(t*v>>15)
    if cut<=v<cut+width:
        return 1,"unresolved",y
    return y-(v<cut),"decrement" if v<cut else "keep",y


def samples(grid):
    ws=set(grid["rv32im","exp"])
    for i,r in enumerate(doc["extrema"]):
        ws.add(0xbf000000+i*65536)
        if not rows[i][2]:
            continue
        for k in (0,4,8):
            for v in r[k+2:k+4]:
                ws.add(v%2**32)
    data=[]
    for w in sorted(ws):
        val,kind,y=compute(w)
        if kind!="out":
            with localcontext() as ctx:
                ctx.prec=62
                u=Decimal(8388608+w%8388608)*Decimal(2)**((w>>23)-406)
                truth=(-u).exp()
                e=next(i for i in range(-1,-16,-1) if Decimal(2)**i<=truth)
                q=truth*Decimal(2)**(23-e)
                assert abs(q-round(q))<Decimal("0.49999999999999999999")
                assert val in (1,((126+e)<<23)+round(q))
        data.append([w,val,kind])
    return data


def main():
    history,dev,pins=target.old.src.host.history()
    helper,isa,deps=target.old.src.machine.helper()
    calls=samples(history)
    results={}
    factor=1.;gift=1.;overlay=1.
    for t in dev.TGT:
        ir=companion(t)
        obj,asm=helper.target_obj(isa,ir,t)
        pc,maps,sizes,rel=isa.image(obj,"probe")
        (H/(t+".s")).write_bytes(asm.encode())
        paths=defaultdict(Counter)
        for r in calls:
            y,n=getattr(isa,helper.ARCH[t][3])(pc,maps,r[0])
            assert y==r[1]
            r.append(n)
            paths[r[2]][n]+=1
        costs={p:max(v) for p,v in paths.items()}
        print(t,sizes,costs)
        assert all(k in costs for k in doc["paths"])
        bins=[[] for _ in range(4)]
        acc=[[],[],[]]
        for w,(old,prob) in history[t,"exp"].items():
            j=(w-0xbf000000)>>17
            if 0<=j<256:
                cnt=doc["bins"][j]
                assert sum(cnt)==131072
                val=sum(n*(costs[k]+(old+1 if i>=3 else 0)) for i,(k,n) in enumerate(zip(doc["paths"],cnt)))/131072
                bins[j//64].append([old,val])
                direct=val
            else:
                val=old+1+costs["out"]
                direct=old
            for g in range(3):
                acc[g].append([old*prob[g],val*prob[g],direct*prob[g]])
        means=[[sum(a) for a in zip(*group)] for group in acc]
        for power,(old,new,free) in zip(dev.W,means):
            factor*=(new/old)**(power/6)
            gift*=(free/old)**(power/6)
        overlay*=(1+sum(sizes.values())/(65536+dev.OLD[t]))**.25
        bands=[[sum(x)/64 for x in zip(*group)] for group in bins]
        print("bins",bands)
        results[t]={"paths":paths,"sections":sizes,"ir":sha(ir.encode()),"elf":sha(obj),
                    "asm":sha(asm.encode()),"bins":bands,"means":means}
    blob=gzip.compress("".join(json.dumps(c)+"\n" for c in calls).encode(),mtime=0)
    (H/"trace.jsonl.gz").write_bytes(blob)
    output={"trace":sha(blob),"calls":len(calls)*2,"dependencies":deps,"history":pins,"targets":results,
        "price_with_overlay":factor*overlay,"price_free_bytes_outside":gift,
        "report":sha((H/"report.json").read_bytes()),"llvm":isa.llvm.llvm_version_info}
    (H/"price.json").write_bytes((json.dumps(output,indent=2)+"\n").encode())
    print(output["calls"],factor*overlay,gift)


if __name__=="__main__":
    main()
