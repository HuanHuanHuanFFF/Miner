"""Same transposition over every changing exponent. Real anchors; external Q5 payload."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from collections import Counter,defaultdict
import probe as p

N=1<<20
SHIFT=20
K=(2<<20)+512
DOM=((102,134),(103,134),(115,131))
Q=32
MASK=0x80000001

def ratio(obj,base,items):
    z=F(1)
    for lane in items:
        for (old,new),power in zip(lane,(11,6,1)):
            z*=F(new,old)**power
    for a,b in zip(obj,base):
        z*=F(65536+a,65536+b)**30
    return float(z)**(1/120),10**120*z<=9**120

def rank(f,w):
    s=w>>31
    M=p.M
    x=F(M+w%M,1<<(150-(w>>23&255)))
    with localcontext() as c:
        c.prec=104
        u=Decimal(x.numerator)/Decimal(x.denominator)
        assert F(u)==x
        z=(u*(1+(f==2))).exp()
        brackets=F(z.next_minus()),F(z.next_plus())
    def cv(v):
        if f==0:
            y=1/v if s else v
        elif f==1:
            y=1/(1+v) if s else v/(1+v)
        else:
            y=(v-1)/(v+1)
        j=y.numerator.bit_length()-y.denominator.bit_length()
        j=max(-126,j-int(y<F(2)**j))
        q=min(0x7f800000,(j+126)*M+y*F(2)**(23-j))
        return int((q+F(1,2))*Q)+(s*p.S*Q if f==2 else 0)
    l,h=map(cv,brackets)
    assert l==h
    return l

def anchors(f):
    lo,hi=DOM[f]
    base=lo*p.M
    count=(hi-lo)*8
    vals=[];wide=0
    for a in range(4096):
        n,s=a%2048,a//2048
        key=a*K%p.U
        assert key>>20==2*n+s and (key<count*(2*N))==(n<count)
    for i in range(2*count):
        w=base+(i//2)*N+(i%2)*p.S
        l,r=rank(f,w),rank(f,w+N-1)
        h=((l+r)//(2*Q))&-65536
        wide=max(wide,abs(l-h*Q),abs(r-h*Q))
        vals.append(h)
    assert wide+2<p.S
    return vals,wide

def expected(f,w,tab):
    lo,hi=DOM[f]
    e=w>>23&255
    if e<lo:
        return "tiny",(0x3f800000,0x3f000000,w)[f],0
    if e>=hi:
        if (w%p.S)>0x7f800000:
            return "nan",w|0x400000,0
        return "upper",((0 if w>=p.S else (0x7f800000 if not f else 0x3f800000))
                 if f!=2 else 0x3f800000|(w&p.S)),0
    z=((((w-lo*p.M)%p.U)>>20)*K)%p.U
    i=z>>20
    q=rank(f,w)-Q*tab[i]+1
    assert -p.S<=q<p.S
    if q&30==0:
        return "miss",MASK,q%p.U
    return "hit",tab[i]+(q>>5),q%p.U

def ir(f,t):
    lo,hi=DOM[f]
    small=["1065353216","1056964608","%w"][f]
    large=["%v = select i1 %negative, i32 0, i32 2139095040",
           "%v = select i1 %negative, i32 0, i32 1065353216",
           "%sign = and i32 %w, -2147483648\n  %v = or i32 %sign, 1065353216"][f]
    data=", ".join(f"i32 {x}" for x in t)
    return f"""@H = internal constant [{len(t)} x i32] [{data}], align 4
define dso_local i32 @front(i32 %w,i32 %p) nounwind {{
entry:
  %d = sub i32 %w,{lo*p.M}
  %u = lshr i32 %d,20
  %k = mul i32 %u,{K}
  %hit = icmp ult i32 %k,{len(t)*N}
  br i1 %hit, label %hot, label %cold
hot:
  %mask = and i32 %p,30
  %pass = icmp ne i32 %mask,0
  br i1 %pass, label %yes, label %no
yes:
  %i = lshr i32 %k,20
  %row = getelementptr inbounds i32, ptr @H, i32 %i
  %h = load i32, ptr %row, align 4
  %j = ashr i32 %p,5
  %a = add i32 %h,%j
  ret i32 %a
no:
  ret i32 2147483649
cold:
  %x = shl i32 %w,1
  %tiny = icmp ult i32 %x,{lo<<24}
  br i1 %tiny, label %low, label %high
low:
  ret i32 {small}
high:
  %negative = icmp slt i32 %w,0
  {large}
  %nan = icmp ugt i32 %x,-16777216
  %quiet = or i32 %w,4194304
  %y = select i1 %nan,i32 %quiet,i32 %v
  ret i32 %y
}}
"""

def decode():
    # Same pinned decoder, additional ABI parameter a1 / r1.
    import types
    p.t.tool.isa()
    src=p.t.tool.t.TRACE.read_text()
    src=src.replace("STOP, STACK, word\n","STOP, STACK, word[0]\n    r[11]=word[1]\n")
    src=src.replace("= word, STACK, STOP | 1\n","= word[0], STACK, STOP | 1\n    r[1]=word[1]\n")
    assert src.count("word[1]")==2
    sim=types.ModuleType("two")
    exec(compile(src,"two","exec"),sim.__dict__)
    return sim

SCALE=1<<64
OLD=(18960,20500)

def main():
    dev=p.t.history()
    sim=decode()
    rows=[]
    sizes=[0,0]
    records={}
    trace=bytearray()
    with p.t.ref.oracle() as calls:
        for f,name in enumerate(p.FN):
            tab,width=anchors(f)
            code=ir(f,tab)
            print(name,len(tab),width,flush=True)
            items=[]
            for w in sorted(dev[name]):
                path,y,q=expected(f,w,tab)
                truth=calls[f](w)
                assert truth==dev[name][w][0] and (path=="miss" or truth==y)
                items.append((w,q,path,y))
            for ti,arch in enumerate(p.ARCH):
                obj,asm=p.t.tool.t.target_obj(sim,code,arch)
                pc,maps,size,_=sim.image(obj,"front")
                assert size[".rodata"]==len(tab)*4
                simcall=getattr(sim,p.t.tool.t.ARCH[arch][3])
                sizes[ti]+=p.allocated(obj)
                cc=defaultdict(Counter)
                lane=[[0]*4 for _ in range(3)]
                for w,q,path,y in items:
                    z,fee=simcall(pc,maps,(w,q))
                    assert y==z,(arch,path,hex(w),hex(q),hex(y),hex(z))
                    trace.extend(p.struct.pack("<IIB",w,q,fee))
                    cc[path][fee]+=1
                    old=dev[name][w][1+ti]
                    for g,wt in enumerate(p.t.weights.weight(w,name)):
                        mass=round(SCALE*wt)
                        a=lane[g]
                        a[0]+=mass*old
                        a[1]+=mass*fee
                        a[2]+=mass*(path in ("hit","miss"))
                        a[3]+=mass*(old+1)*(path=="miss")
                rows.append(lane)
                records[name+"/"+arch]={"max_abs":width,"rows":len(tab),"alloc":p.allocated(obj),
                    "ir":p.sha(code.encode()),"elf":p.sha(obj),"asm":p.sha(asm.encode()),
                    "paths":{k:dict(v) for k,v in cc.items()},"sums":lane}
                print(arch,{k:dict(v) for k,v in cc.items()},flush=True)
    prices={}
    for label,b in (("front",sizes),("8K",[8192]*2),("extra8K",[8192+a for a in sizes])):
        def estimate(x):
            grid=[[(old,probe+miss+x*active) for old,probe,active,miss in lane] for lane in rows]
            return ratio(b,OLD,grid)
        lo,hi=-10000,30000
        assert estimate(F(lo,1000))[1] and not estimate(F(hi,1000))[1]
        while hi-lo>1:
            m=(lo+hi)//2
            if estimate(F(m,1000))[1]:
                lo=m
            else:
                hi=m
        prices[label]={"bytes":b,"remaining_milli":lo,"points":{a:estimate(a)[0] for a in (0,4,6,8,12)}}
    print(prices)
    data={"script":p.sha(p.Path(__file__).read_bytes()),"probe":p.sha((p.HERE/"probe.py").read_bytes()),
          "targets":records,"prices":prices,"trace":p.save("full.bin",bytes(trace))}
    p.save("full.json",(p.json.dumps(data,indent=1)+"\n").encode())

if __name__=="__main__":
    main()
