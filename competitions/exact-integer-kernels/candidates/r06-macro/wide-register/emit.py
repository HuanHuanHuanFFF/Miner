"""Emit a shared mantissa-power register probe as integer C11 and LLVM IR.

The math here is forward: align the unchanged input mantissa into the local
output grid, track the nonlinear displacement in input ticks, and pack each
interval endpoint straight into a binary32 word. No threshold or fit tables.
"""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
# Reuse just the previously checked, read-only unsigned C/IR emitter.
sys.path.insert(0,str(HERE.parent/"inverse-atlas"))
from build_atlas import Source

LIM=0x7a000000  # twice the raw magnitude word at 2^-5
EXP_BASE=0x3f800000
SIG_BASE=0x3f000000


def neg(p,x):
    return p.op("sub",0,x)


def guard_call(p,cnd,fun,*args):
    i=p.guards
    p.guards+=1
    p.c.append(f"    if ({cnd}) return {fun}({', '.join(map(p.cv,args))});")
    p.ir += [f"  br i1 %{cnd}, label %r{i}, label %p{i}",f"r{i}:",
             f"  %call{i} = call i32 @{fun}({', '.join('i32 '+p.irv(a) for a in args)})",
             f"  ret i32 %call{i}",f"p{i}:"]


def clipshift():
    p=Source("shr0",["x","k"])
    f=p.op
    return p.ret(p.pick(f("ult","k",32),f("lshr","x",f("and","k",31)),0))


def div_short(name,m):
    p=Source(name,["n"])
    f=p.op
    return p.ret(f("lshr",f("mul","n",m),15))


def div3_long():
    p=Source("div3long",["n"])
    f=p.op
    hi=f("mul",f("lshr","n",7),349526)
    lo=f("lshr",f("mul",f("and","n",127),349526),7)
    return p.ret(f("lshr",f("add",hi,lo),13))


def pack_signed():
    p=Source("pack_signed",["anchor","rank","s"])
    f=p.op
    d=f("add",f("xor","rank",neg(p,"s")),"s")
    return p.ret(f("add","anchor",d))


def interval():
    p=Source("project",["low","high","k","s","anchor"])
    f=p.op
    h=f("shl",1,f("sub","k",1))
    zl=f("lshr",f("add","low",h),"k")
    zh=f("lshr",f("sub",f("add","high",h),1),"k")
    r=p.call("pack_signed","anchor",zl,"s")
    return p.ret(p.pick(f("eq",zl,zh),r,0))


def mag_linear(name,exp):
    p=Source(name,["m","a","k","s"])
    f=p.op
    if not exp:
        h=f("shl",1,f("sub","k",1))
        rr=f("lshr",f("add","m",f("sub",h,1)),"k")
        return p.ret(p.call("pack_signed",SIG_BASE,rr,"s"))
    d=f("shl",1,f("sub",25,"a"))
    plus=f("eq","s",0)
    down=f("sub","m",d)
    up=f("add","m",d)
    return p.ret(p.call("project",p.pick(plus,"m",down),p.pick(plus,up,"m"),"k","s",EXP_BASE))


def power_register(p,m):
    f=p.op
    v=f("lshr",m,8)
    p2=f("mul",v,v)
    hi=f("lshr",p2,16)
    cube=f("mul",hi,v)
    return v,p2,hi,cube


def exp_poly():
    p=Source("exp_poly",["m","a","k","s"])
    f=p.op
    _,square,high,cube=power_register(p,"m")
    t=f("mul",high,high)
    q2=f("lshr",square,f("add","a",8))
    aa=f("shl","a",1)
    q3=p.call("div3s",p.call("shr0",cube,f("add",aa,7)))
    q4=p.call("div3s",p.call("shr0",t,f("add",f("add",aa,"a"),8)))
    d2=f("add",2,f("lshr",512,"a"))
    q24=f("add",q2,q4)
    m3=f("add","m",q3)
    plus=f("eq","s",0)
    up=f("add",m3,q24)
    dn=f("sub",m3,q24)
    zl=p.pick(plus,up,f("sub",dn,f("add",d2,2)))
    zh=p.pick(plus,f("add",up,f("add",d2,5)),f("add",dn,3))
    return p.ret(p.call("project",zl,zh,"k","s",EXP_BASE))


def sig_poly():
    p=Source("sig_poly",["m","a","k","s"])
    f=p.op
    _,_,_,cube=power_register(p,"m")
    sh=f("add",f("shl","a",1),8)
    q3=p.call("div3s",p.call("shr0",cube,sh))
    z=f("sub","m",q3)
    return p.ret(p.call("project",f("sub",z,2),f("add",z,1),"k","s",SIG_BASE))


def tanh_pack():
    p=Source("tanh_pack",["anchor","q"])
    f=p.op
    seam=f("lshr","q",31)
    r=f("lshr",f("add",f("shl","q",seam),0x80000010),5)
    return p.ret(f("add","anchor",f("sub",r,0x04000000)))


def tanh_poly():
    p=Source("tanh_poly",["m","a","w"])
    f=p.op
    v,_,high,cube=power_register(p,"m")
    tor=f("shl","a",1)
    q3=p.call("div3long",f("lshr",cube,f("add",tor,1)))
    p5=f("mul",f("lshr",f("mul",high,high),16),v)
    sh5=f("sub",f("shl","a",2),2)
    q5=p.call("div15s",p.call("shr0",p5,sh5))
    n=f("shl",f("and","w",0x7fffff),5)
    h=f("sub",n,f("sub",q3,q5))
    err=f("add",3,f("lshr",11,f("sub",tor,12)))
    anchor=f("and","w",0xff800000)
    lo=p.call("tanh_pack",anchor,f("sub",h,err))
    hi=p.call("tanh_pack",anchor,f("add",h,2))
    return p.ret(p.pick(f("eq",lo,hi),lo,0))


def entry(fn):
    p=Source("wr_"+fn,["w"],internal=False)
    f=p.op
    d=f("shl","w",1)
    p.guard(f("uge",d,LIM),0)
    a=f("sub",127,f("lshr",d,24))
    # Sentinel could equal tanh(+0). The harness classifies this one
    # domain-plus-output legitimately as +0; negative zero retains its sign.
    if fn=="tanh":
        p.guard(f("uge",a,13),"w")
        m=f("or",f("and","w",0x7fffff),0x800000)
        return p.ret(p.call("tanh_poly",m,a,"w"))
    ex=fn=="exp"
    s=f("lshr","w",31)
    k=f("sub",a if ex else f("add",a,1),s)
    p.guard(f("uge",k,25),EXP_BASE if ex else SIG_BASE)
    m=f("or",f("and","w",0x7fffff),0x800000)
    guard_call(p,f("uge",a,14 if ex else 12),"exp_lin" if ex else "sig_lin",m,a,k,s)
    return p.ret(p.call("exp_poly" if ex else "sig_poly",m,a,k,s))


def write():
    src=[clipshift(),div_short("div3s",10923),div_short("div15s",2185),div3_long(),
         pack_signed(),interval(),mag_linear("exp_lin",True),mag_linear("sig_lin",False),
         exp_poly(),sig_poly(),tanh_pack(),tanh_poly(),
         *(entry(f) for f in ("exp","sigmoid","tanh"))]
    c=["/* Generated by emit.py. All arithmetic is unsigned; no tables. */",
       "/* Research probe; outside or unresolved returns 0, not a kernel. */",""]
    ir=[]
    for p in src:
        c+=p.c
        ir+=p.ir
    (HERE/"wide.c").write_text("\n".join(c),encoding="ascii",newline="\n")
    (HERE/"wide.ll").write_text("\n".join(ir),encoding="ascii",newline="\n")


if __name__=="__main__":
    write()
