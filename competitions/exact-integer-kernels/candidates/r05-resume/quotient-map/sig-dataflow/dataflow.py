"""Standalone typed-index hot-path subset of public #50's Thumb sigmoid.

Run `python -B run.py`. No old C is copied as fallback; 0/1 are status words.
"""
from dataclasses import dataclass
import re


MOD=1<<32
MASK=MOD-1
SIGN=1<<31
LOW=0x3e800000
MID=0x40000000
NEG_EP_END=0x405b0000
NEG_END=0x40de0000
POS_END=0x41580000
SHAPES=("typed","split","packed")
# Widths of low fields, then their biases. B is Q's original low byte.
PACK=((6,8,0,0),(5,10,96,928),(7,11,96,5248))


def signed(x):
    return (x+SIGN)%MOD-SIGN


def table(src,name):
    text=src.split(f" {name}[]={{",1)[1].split("};",1)[0]
    return [tuple(map(int,re.findall(r"(\d+)u",s))) for s in re.findall(r"\{([^{}]+)\}",text)]


def q2(r,f):
    q,v,c=r
    a=signed(q-c*f)>>15
    return (v+(q&255)*f+(signed(a*f)>>15))&MASK


def ep(r,f):
    q,v,p=r
    b=((p-(q&255)*f)&MASK)>>15
    a=((q-b*f)&MASK)>>15
    return (v+(p&65535)*f+(((a*f)&MASK)>>15))&MASK


def bisect(lo,hi,side):
    assert not side(lo) and side(hi-1)
    while hi-lo>1:
        m=(hi+lo)//2
        if side(m):
            hi=m
        else:
            lo=m
    return hi


def setup(src):
    eps=table(src,"t_eps")
    bank=table(src,"t_crows")
    low=[r[:3] for r in eps[:384]]
    high=[r[:3] for r in eps[384:728]]
    deep=bank[:131]
    assert len(eps)==729 and len(high)==344 and len(deep)==131
    assert all(len(r)==3 for t in (low,high,deep) for r in t)

    # Monotonic lifted Q2: C < 2^15, so successive a decrements
    # by at most 1; positive integer slope B >= 60 dominates.
    checks=[]
    packed=[]
    for i,(q,v,c) in enumerate(low):
        b,k,bb,cb=PACK[i>>7]
        olda0= signed(q)>>15
        olda1= signed(q-65535*c)>>15
        residue=((c-cb)<<b)|((q&255)-bb)
        assert 0< c < 32768 and 60<= (q&255) <=255
        assert 0<=c-cb<1<<k and 0<=(q&255)-bb<1<<b
        per=1<<(b+k)
        # Nearest Q' in this residue class, possibly a small negative value.
        new=((q-residue+per//2)//per)*per+residue
        assert abs(new-q)<=per//2
        assert -SIGN <= min(q,new)-c*65535 <= max(q,new)<SIGN
        bound=lambda x:max(abs(x>>15),abs((x-c*65535)>>15))
        assert max(bound(q),bound(new))*65535<SIGN
        assert -65536*4< olda1 <= olda0 < 65536
        assert (signed(v)+((q&255)+2)*65535)<SIGN
        if i+1<len(low):
            assert signed(q2(low[i],65535))<signed(low[i+1][1])
        packed.append((new&MASK,v))
        checks.append({"row":i,"signed_q_prime":new,"abs_delta_q":abs(q-new),
                       "signed_a_extremes":[olda1,olda0],"err_y":2*((per//2+32767)//32768)})
    evalq=lambda w:q2(low[(w-LOW)>>16],w&65535)
    eb=lambda w:ep(high[(w-MID)>>16],w&65535)
    cut0=bisect(LOW,MID,lambda w:evalq(w)<SIGN)
    cut1=bisect(cut0,MID,lambda w:bool(((2*evalq(w)+129)&MASK)&SIGN))
    cut2=bisect(MID,NEG_EP_END,lambda w:bool(((2*eb(w)-135)&MASK)&SIGN))
    return {"qr":low,"er":high,"dr":deep,"pack":packed},(cut0,cut1,cut2),checks


@dataclass
class Block:
    name: str
    seq: list
    term: tuple|None=None

    def v(self,n,op,a,b):
        n=self.name+"_"+n
        assert not any(t[0]==n for t in self.seq),n
        self.seq.append((n,op,a,b))
        return n

    def load(self,n,arr,i,k):
        n=self.name+"_"+n
        assert not any(t[0]==n for t in self.seq),n
        self.seq.append((n,"load",i,(arr,k)))
        return n

    def go(self,t):
        self.term=("jump",t)

    def if_(self,c,t,f):
        self.term=("if",c,t,f)

    def ret(self,q):
        self.term=("ret",q)


class CFG:
    def __init__(self,shape,rows):
        self.name="sig_fast_"+shape
        self.rows=rows
        self.blocks=[]

    def block(self,n):
        b=Block(n,[])
        assert not any(x.name==n for x in self.blocks)
        self.blocks.append(b)
        return b

    def decl(self,ary):
        return f"df_r{len(self.rows[ary][0])}"

    def c(self):
        ops={"add":"+","sub":"-","mul":"*","and":"&","xor":"^","lshr":">>","shl":"<<","ugt":">","ult":"<","ne":"!="}
        val=lambda x:f"0x{x&MASK:x}u" if isinstance(x,int) else x
        parts=[f"uint32_t {self.name}(uint32_t w)","{"]
        for b in self.blocks:
            if b is not self.blocks[0]:
                parts.append(b.name+": ;")
            for n,op,a,v in b.seq:
                line=f"{v[0]}[{val(a)}].{chr(97+v[1])}" if op=="load" else f"{val(a)} {ops[op]} {val(v)}"
                parts.append(f"    uint32_t {n} = {line};")
            op,*xs=b.term
            if op=="ret":
                parts.append(f"    return {val(xs[0])};")
            elif op=="jump":
                parts.append(f"    goto {xs[0]};")
            else:
                c,t,f=xs
                parts.append(f"    if ({val(c)}) goto {t}; else goto {f};")
        return "\n".join(parts+["}",""])

    def ir(self):
        cmps=("ugt","ult","ne")
        val=lambda x:str(x&MASK) if isinstance(x,int) else "%"+x
        parts=[f"define dso_local i32 @{self.name}(i32 %w) {{"]
        for b in self.blocks:
            parts.append("L_"+b.name+":")
            for n,op,a,v in b.seq:
                if op=="load":
                    arr,k=v
                    fmt=f"[{len(self.rows[arr])} x %{self.decl(arr)}]"
                    parts.extend([f"  %{n}_at = getelementptr inbounds {fmt}, ptr @{arr}, i32 0, i32 {val(a)}, i32 {k}",
                                  f"  %{n} = load i32, ptr %{n}_at, align 4"])
                else:
                    op=("icmp "+op) if op in cmps else op
                    parts.append(f"  %{n} = {op} i32 {val(a)}, {val(v)}")
            op,*xs=b.term
            if op=="ret":
                parts.append(f"  ret i32 {val(xs[0])}")
            elif op=="jump":
                parts.append(f"  br label %L_{xs[0]}")
            else:
                c,t,f=xs
                parts.append(f"  br i1 {val(c)}, label %L_{t}, label %L_{f}")
        return "\n".join(parts+["}",""])


def arshift(b,name,x,n):
    # Fully defined unsigned encoding of sign-extended right shift.
    a=b.v(name+"_bias","xor",x,SIGN)
    c=b.v(name+"_q","lshr",a,n)
    return b.v(name,"sub",c,1<<(31-n))


def qfinish(p,prefix,y,w,neg,cuts,shape,err):
    # Dispatch to the same section as the parent. Packed has E ticks of
    # uncertainty, so chart choice uses the exact raw-word cut, not y'.
    n=p.block(prefix+"_sgn")
    n.if_(neg,prefix+"_neg",prefix+"_pos")

    def guarded(tag,coord,s,lower,base,kind,uncertainty,arith=False):
        b=p.block(prefix+"_"+tag)
        if coord=="pos":
            v=b.v("z","sub",y,128)
        elif coord=="qplus":
            v=b.v("z","add",b.v("two","shl",y,1),129)
        elif coord=="last":
            v=b.v("z","add",y,160)
        else:
            v=y
        q=b.v("f","and",v,(1<<s)-1)
        if uncertainty:
            low=b.v("margin","sub",q,lower+uncertainty)
            bad=b.v("bad","ugt",low,(1<<s)-1-lower-2*uncertainty)
        else:
            bad=b.v("bad","ult",q,lower)
        b.if_(bad,"miss",prefix+"_"+tag+"_ok")
        c=p.block(prefix+"_"+tag+"_ok")
        rank=arshift(c,"round",v,s) if arith else c.v("round","lshr",v,s)
        c.ret(c.v("ret",kind,base,rank))

    n=p.block(prefix+"_neg")
    if shape=="typed":
        old=n.v("signy","ugt",y,SIGN-1)
    else:
        old=n.v("below","ult",w,cuts[0])
    n.if_(old,prefix+"_low",prefix+"_aux")
    n=p.block(prefix+"_aux")
    if shape=="typed":
        z=n.v("comp","add",n.v("double","shl",y,1),129)
        top=n.v("high","ugt",z,SIGN-1)
    else:
        top=n.v("above","ugt",w,cuts[1]-1)
    n.if_(top,prefix+"_end",prefix+"_middle")
    guarded("pos","pos",9,4,0x3f400001,"add",err,True)
    guarded("low","self",8,3,0x3e7fffff,"sub",err,True)
    guarded("middle","qplus",8,7,0x3e7fffff,"sub",2*err)
    guarded("end","last",6,4,0x3f000000,"sub",err)


def qpath(p,prefix,lo,m,idx,neg,cuts,shape,group=None):
    b=p.block(prefix)
    if group is None:
        q,v,c=(b.load(n,"qr",idx,j) for j,n in enumerate("qvc"))
        byte=b.v("byte","and",q,255)
        err=0
    else:
        bits,c_bits,bb,cb=PACK[group]
        q,v=(b.load(n,"pack",idx,j) for j,n in enumerate("qv"))
        code=b.v("code","and",q,(1<<bits)-1)
        cbits=b.v("c_bits","and",b.v("cshift","lshr",q,bits),(1<<c_bits)-1)
        byte=b.v("byte","add",code,bb) if bb else code
        c=b.v("c","add",cbits,cb) if cb else cbits
        err=(1,1,4)[group]*2
    a=arshift(b,"a",b.v("qr","sub",q,b.v("cf","mul",c,lo)),15)
    frac=arshift(b,"fr",b.v("af","mul",a,lo),15)
    y=b.v("y","add",b.v("low","add",v,b.v("linear","mul",byte,lo)),frac)
    b.go(prefix+"_sgn")
    qfinish(p,prefix,y,m,neg,cuts,shape,err)


def build(shape,rows,cuts):
    p=CFG(shape,rows)
    b=p.block("entry")
    m=b.v("mag","and","w",SIGN-1)
    neg=b.v("negative","ugt","w",SIGN-1)
    lo=b.v("low16","and","w",65535)
    b.if_(b.v("toosm","ult",m,LOW),"out","scope")
    b=p.block("scope")
    b.if_(b.v("q2","ult",m,MID),"qdispatch","high")
    b=p.block("qdispatch")
    idx=b.v("i","sub",b.v("hr","lshr",m,16),LOW>>16)
    if shape=="packed":
        b.if_(b.v("first","ult",idx,128),"q0","qbands")
        b=p.block("qbands")
        b.if_(b.v("second","ult",idx,256),"q1","q2")
        for g in range(3):
            qpath(p,f"q{g}",lo,m,idx,neg,cuts,shape,g)
    else:
        b.go("q")
        qpath(p,"q",lo,m,idx,neg,cuts,shape)
    b=p.block("high")
    b.if_(neg,"neg_high","pos_high")
    b=p.block("pos_high")
    b.if_(b.v("ok","ult",m,POS_END),"ep0","out")
    b=p.block("neg_high")
    b.if_(b.v("ep","ult",m,NEG_EP_END),"ep0","deepguard")
    b=p.block("deepguard")
    b.if_(b.v("ok","ult",m,NEG_END),"deep","out")
    b=p.block("ep0")
    i=b.v("idx","sub",b.v("ms","lshr",m,16),MID>>16)
    q,v,pp=(b.load(n,"er",i,j) for j,n in enumerate(("q","v","p")))
    q8=b.v("q8","and",q,255)
    slope=b.v("b","lshr",b.v("b0","sub",pp,b.v("bsub","mul",q8,lo)),15)
    a=b.v("a","lshr",b.v("a0","sub",q,b.v("asub","mul",slope,lo)),15)
    lin=b.v("linear","mul",b.v("p16","and",pp,65535),lo)
    frac=b.v("fr","lshr",b.v("frac","mul",a,lo),15)
    y=b.v("y","add",b.v("va","add",v,lin),frac)
    b.if_(neg,"epneg","eppos")
    b=p.block("eppos")
    if shape=="typed":
        z=b.v("z","sub",b.v("small","lshr",y,2),192)
        test=b.v("residue","and",z,255)
        limit,s=1,8
    else:
        z=b.v("z","sub",y,768)
        test=b.v("residue","and",z,1023)
        limit,s=4,10
    b.if_(b.v("bad","ult",test,limit),"miss","eppos_ok")
    b=p.block("eppos_ok")
    b.ret(b.v("out","add",0x3f400001,b.v("rank","lshr",z,s)))
    b=p.block("epneg")
    z=b.v("near","sub",b.v("two","shl",y,1),135)
    c=b.v("upper","ugt",z,SIGN-1) if shape=="typed" else b.v("upper","ugt",m,cuts[2]-1)
    b.if_(c,"epneg_far","epneg_near")
    b=p.block("epneg_near")
    b.if_(b.v("bad","ugt",b.v("phase","and",z,255),248),"miss","epneg_near_ok")
    b=p.block("epneg_near_ok")
    b.ret(b.v("out","sub",0x3e000001,b.v("rank","lshr",z,8)))
    b=p.block("epneg_far")
    z=b.v("z","sub",b.v("four","shl",y,2),128)
    b.if_(b.v("bad","ult",b.v("phase","and",z,255),20),"epneg_special","epneg_far_ok")
    b=p.block("epneg_far_ok")
    b.ret(b.v("out","sub",0x3d800003,b.v("rank","lshr",z,8)))
    b=p.block("epneg_special")
    t=b.v("t","add",0x17fffff8,b.v("tr","lshr",y,5))
    h=b.v("h","sub",0x4c7fffff,b.v("stage","lshr",t,1))
    b.if_(b.v("not","ne",h,0x3d708b74),"miss","epneg_special_ok")
    b=p.block("epneg_special_ok")
    b.ret(0x3d708b74)
    b=p.block("deep")
    i=b.v("idx","sub",b.v("ms","lshr",m,16),NEG_EP_END>>16)
    pp,v,q=(b.load(n,"dr",i,j) for j,n in enumerate(("p","v","q")))
    t=b.v("fc","sub",lo,32768)  # signed residue represented in uint32
    b0=b.v("b0","sub",q,b.v("fcq","mul",b.v("q8","and",q,255),t))
    sl=b.v("b","lshr",b0,14)
    s=b.v("s","sub",pp,arshift(b,"ds",b.v("st","mul",sl,t),11))
    vh=b.v("vh","mul",b.v("s_hi","lshr",s,16),t)
    vl=arshift(b,"vl",b.v("mix","mul",b.v("s_lo","and",s,65535),t),16)
    x=b.v("val","sub",b.v("plus","add",vh,vl),v)
    b.if_(b.v("negative","ugt",x,SIGN-1),"miss","deep_test")
    b=p.block("deep_test")
    b.if_(b.v("bad","ult",b.v("phase","and",x,255),10),"miss","deep_ok")
    b=p.block("deep_ok")
    t=b.v("bias","add",0x3a800001,b.v("pexp","shl",b.v("p3","and",pp,7),23))
    b.ret(b.v("out","sub",t,b.v("rank","lshr",x,8)))
    p.block("miss").ret(1)
    p.block("out").ret(0)
    return p


def emit(src,builddir):
    rows,cuts,checks=setup(src)
    for mode in SHAPES:
        used={k:v for k,v in rows.items() if k in ("er","dr","pack" if mode=="packed" else "qr")}
        p=build(mode,used,cuts)
        c=["/* Generated by dataflow.py; 0 outside, 1 needed original cold path. */",
           "struct df_r3 { uint32_t a,b,c; };","struct df_r2 { uint32_t a,b; };"]
        llvm=["%df_r3 = type { i32, i32, i32 }","%df_r2 = type { i32, i32 }"]
        for name,ws in used.items():
            c.append(f"static const struct {p.decl(name)} {name}[{len(ws)}] = {{")
            c.extend("    {" + ", ".join(f"0x{x:08x}u" for x in w)+"}," for w in ws)
            c.append("};")
            t=f"%{p.decl(name)}"
            a=",\n".join(t+" {"+", ".join(f"i32 {x}" for x in w)+"}" for w in ws)
            llvm.append(f"@{name} = internal unnamed_addr constant [{len(ws)} x {t}] [\n{a}\n], align 4")
        (builddir/f"{mode}.c").write_text("\n".join(c+[p.c()]),encoding="ascii",newline="\n")
        (builddir/f"{mode}.ll").write_text("\n".join(llvm+[p.ir()]),encoding="ascii",newline="\n")
    return rows,cuts,checks
