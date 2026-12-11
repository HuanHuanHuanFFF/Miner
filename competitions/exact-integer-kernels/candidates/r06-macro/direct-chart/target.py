"""Real companion-object experiments: phase, affine exits, and positive-exp q exit."""
from collections import Counter, defaultdict
import gzip
import importlib.util
import json
import math
from pathlib import Path
import struct
from time import monotonic

from check import FN, NO, dev, native, bind, raw_z, num, boundaries, input_w, backend
from proof import HERE, LO, HI, SIGN, digest, read_bank, store


def load(p,n,h):
    assert digest(p)==h
    s=importlib.util.spec_from_file_location(n,p)
    m=importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


class E:
    def __init__(self,out,arch,name):
        self.out=out
        self.n=0
        self.thumb=arch=="thumbv6m"
        self.lines=[f"define dso_local i32 @{name}(i32 %w) nounwind {{","entry:"]

    def ins(self,t):
        self.n+=1
        x=f"%v{self.n}"
        self.lines.append(f"    {x} = {t}")
        return x

    def op(self,k,a,b,t="i32"):
        return self.ins(f"{k} {t} {a}, {b}")

    def cmp(self,k,a,b,t="i32"):
        return self.op("icmp "+k,a,b,t)

    def cast(self,k,a,t="i1",u="i32"):
        return self.ins(f"{k} {t} {a} to {u}")

    def sel(self,g,a,b,t="i32"):
        return self.ins(f"select i1 {g}, {t} {a}, {t} {b}")

    def at(self,tab,n,t,j):
        a=self.ins(f"getelementptr inbounds [{n} x {t}], ptr @{tab}, i32 0, i32 {j}")
        return self.ins(f"load {t}, ptr {a}, align {2 if t=='i16' else 4}")

    def guard(self,test):
        b=f"cont{len(self.lines)}"
        self.lines.extend([f"    br i1 {test}, label %{b}, label %decline",b+":"])

    def wide(self,a,b,signed=False):
        p=self.op
        ext=lambda v:self.cast("sext" if signed else "zext",v,"i32","i64")
        if not self.thumb:
            return p("mul",ext(a),ext(b),"i64")
        # Same exact signed/unsigned product as C, using only native low MUL
        # on M0+: 16-bit low limbs plus signed/unsigned high limbs.
        l,k=p("and",a,65535),p("and",b,65535)
        sh="ashr" if signed else "lshr"
        h,j=p(sh,a,16),p(sh,b,16)
        prod=p("mul",l,k)
        t=p("add",p("mul",h,k),p("lshr",prod,16))
        u=p("add",p("mul",l,j),p("and",t,65535))
        hi=p("add",p("add",p("mul",h,j),p(sh,t,16)),p(sh,u,16))
        lo=p("or",p("shl",u,16),p("and",prod,65535))
        zx=lambda v:self.cast("zext",v,"i32","i64")
        return p("or",p("shl",zx(hi),32,"i64"),zx(lo),"i64")

    def scale(self,a,b,k,signed=False):
        return self.cast("trunc",self.op("lshr",self.wide(a,b,signed),k,"i64"),"i64","i32")

    def phase(self,fn):
        p=self.op
        mag=p("and","%w",SIGN-1)
        z=p("add",mag,1<<23) if fn=="tanh" else mag
        self.guard(self.cmp("ult",p("sub",z,LO),HI-LO))
        b=p("sub",p("lshr",z,23),122)
        x=p("shl",p("or",p("and",z,0x7fffff),0x800000),b)
        t=self.cmp("ult",z,0x3f61a1b4)
        j=p("mul",p("sub",p("sub",p("lshr",x,22),1),self.cast("zext",t)),3)
        a,c,d=[self.at("rows",1533,"i32",v) for v in (j,p("add",j,1),p("add",j,2))]
        g=p("and",c,0xfffffff)
        c1=self.sel(t,g,p("sub",0,g))
        c2,c3=p("ashr",d,14),p("ashr",p("shl",d,18),18)
        u=p("sub",p("and",x,0x3fffff),0x200000)
        f=lambda v:self.scale(v,u,21,True)
        y=p("add",a,f(p("add",c1,f(p("add",c2,f(c3))))))
        l,h=p("sub",y,6),p("add",y,6)
        b0=p("lshr",c,28)
        def offset(v):
            return p("sub",p("lshr",v,31),self.cast("zext",self.cmp("ult",v,1<<30)))
        d0,d1=offset(l),offset(h)
        self.guard(self.cmp("eq",d0,d1))
        sh=p("add",6,d0)
        m=p("lshr",l,sh)
        self.guard(self.cmp("eq",m,p("lshr",h,sh)))
        e=p("add",b0,d0)
        bias=p("and",p("lshr",0x06998765,p("shl",b,2)),15)
        pack=p("or",p("shl",p("sub",e,bias),29),p("shl",p("sub",m,1<<24),5))
        return z,t,bias,pack,y,b0

    def depack(self,bias,pack):
        p=self.op
        e=p("add",p("lshr",pack,29),bias)
        m=p("add",p("and",p("lshr",pack,5),0xffffff),1<<24)
        return e,m

    def affine(self,fn,t,bias,pack):
        p=self.op
        e,m=self.depack(bias,pack)
        sg=p("lshr","%w",31)
        if fn=="exp":
            self.guard(p("and",self.cmp("eq",sg,1),p("xor",t,"true","i1"),"i1"))
        else:
            self.guard(t)
        if fn=="sigmoid":
            k=p("sub",p("sub",13,e),sg)
            r=p("lshr",p("add",m,p("shl",1,p("sub",k,1))),k)
            return self.sel(self.cmp("eq",sg,0),p("add",0x3f000000,r),p("sub",0x3f000000,r))
        a=p("add",p("shl",p("add",e,114),23),p("lshr",p("add",m,1),1))
        return p("or",a,p("and","%w",SIGN)) if fn=="tanh" else a

    def nonlinear(self,t,bias,pack,y,b0):
        # Full q-chart positive-exp lane. N=2^25,D=m after normalization
        # (at the power upper edge N==2D is intentional). One RNE anchor,
        # then two determinant signs at ONE actual midpoint.
        p=self.op
        self.guard(p("and",self.cmp("uge","%w",0),p("xor",t,"true","i1"),"i1"))
        self.guard(self.cmp("ult","%w",SIGN))
        e,m=self.depack(bias,pack)
        v,x=p("shl",m,7),p("shl",p("sub",1<<25,m),7)
        r=self.cast("zext",self.at("seeds",128,"i16",p("sub",p("lshr",v,24),128)),"i16","i32")
        r=p("shl",r,16)
        for _ in range(2):
            a=self.scale(v,r,32)
            r=self.scale(r,p("sub",SIGN,a),30)
        approx=p("add",self.wide(x,r),1<<38,"i64")
        k=p("add",1<<23,self.cast("trunc",p("lshr",approx,39,"i64"),"i64","i32"))
        mk=self.wide(m,p("shl",k,1))
        ma=self.cast("zext",m,"i32","i64")
        ku=self.cast("zext",self.cmp("ult",p("add",mk,ma,"i64"),1<<49,"i64"))
        kd=self.cast("zext",self.cmp("uge",p("sub",mk,ma,"i64"),1<<49,"i64"))
        aw=p("add",p("shl",p("sub",137,e),23),p("sub",p("add",k,ku),kd))
        w=p("sub",aw,1)
        s=p("sub",p("sub",193,b0),p("lshr",w,23))
        odd=p("add",p("shl",p("or",p("and",w,0x7fffff),0x800000),1),1)
        # The product 2^(42-b0+s_mid) is in [2^53,2^57].
        mid=p("shl",self.cast("zext",p("shl",1,p("sub",s,32)),"i32","i64"),32,"i64")
        lo,hi=[self.wide(p("add",y,d),odd) for d in (-6,6)]
        l,h=self.cmp("ult",lo,mid,"i64"),self.cmp("ult",hi,mid,"i64")
        self.guard(p("and",self.cmp("eq",l,h,"i1"),
                     p("and",self.cmp("ne",lo,mid,"i64"),self.cmp("ne",hi,mid,"i64"),"i1"),"i1"))
        return p("sub",aw,self.cast("zext",p("xor",l,"true","i1")))

    def end(self,y,sentinel):
        self.out.extend(self.lines+[f"    ret i32 {y}","decline:",f"    ret i32 {sentinel}","}",""])


def ir(arch):
    vals=read_bank()
    out=["@rows = internal constant [1533 x i32] ["+", ".join(f"i32 {x}" for x in vals[:1533])+'], section ".rodata", align 4',
         "@seeds = internal constant [128 x i16] ["+", ".join(f"i16 {x}" for x in vals[1533:])+'], section ".rodata", align 2',""]
    for fn in FN:
        for mode in ("phase","affine",*(("nonlinear",) if fn=="exp" else ())):
            d=E(out,arch,mode+"_"+fn)
            _,t,b,pack,y,e=d.phase(fn)
            v=pack if mode=="phase" else d.affine(fn,t,b,pack) if mode=="affine" else d.nonlinear(t,b,pack,y,e)
            d.end(v,NO if mode=="phase" else 0)
    return "\n".join(out)


def helpers():
    h=load(HERE.parent/"modular-rank-lift/common.py","direct_isa",
           "532800042611877a4fa3935d750454b5170f639db124972e6a352ec8dab6fd7d")
    assert digest(h.t.TRACE)=="be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    isa=h.isa()
    src=h.t.TRACE.read_text(encoding="utf-8")
    tag="""            if code == 1:
                assert f == 0
                w = u * v"""
    x="""            if code == 1:
                if f == 0: w = u * v
                elif f == 1: w = (signed(u) * signed(v)) >> 32
                elif f == 2: w = (signed(u) * v) >> 32
                elif f == 3: w = (u * v) >> 32
                else: raise ValueError((f, hex(i), hex(pc)))"""
    assert src.count(tag)==1
    a=src.index("def rv32("); b=src.index("\ndef thumb(",a)
    exec(compile(src[a:b].replace(tag,x),str(h.t.TRACE),"exec"),isa.__dict__)
    return h,isa


def verify():
    before=monotonic()
    h,isa=helpers()
    hist,meta=dev()
    report=json.loads((HERE/"check.json").read_bytes())
    z=(HERE/"host-dev.jsonl.gz").read_bytes()
    assert digest(HERE/"host-dev.jsonl.gz")==report["trace_sha256"]
    native_ref={(f,int(w,16)):(int(v,16),st,aff) for f,w,_,st,aff,_,v,_ in map(json.loads,gzip.decompress(z).splitlines())}
    boundary,ss=boundaries()
    assert ss==report["all_output_power_crossings"]
    assert h.t.sha(struct.pack(f"<{len(boundary)}I",*sorted(boundary)))==report["boundary_words_sha256"]
    archive,obs,rows,edges={}, {}, [], []
    for a,(_,_,_,call) in h.t.ARCH.items():
        text=ir(a)
        elf,asm=h.t.target_obj(isa,text,a)
        (HERE/f"probe-{a}.ll").write_bytes(text.encode("ascii"))
        (HERE/f"probe-{a}.s").write_bytes(asm.encode("ascii"))
        (HERE/f"probe-{a}.elf").write_bytes(elf)
        emu=getattr(isa,call)
        by=defaultdict(Counter)
        entries={}
        for f in FN:
            for mode in ("phase","affine",*(("nonlinear",) if f=="exp" else ())):
                pc,img,sz,rel=isa.image(elf,mode+"_"+f)
                entries[mode,f]=(pc,img)
        with native() as (lib,_):
            ph=bind(lib,"dc_phase",1)
            for f in FN:
                for w,(expected,n) in hist[a,f].items():
                    v,stage,aff=native_ref[f,w]
                    zz=raw_z(w,f)
                    p0,np=emu(*entries["phase",f],w)
                    assert p0==ph(zz),(a,f,hex(w),hex(p0),hex(ph(zz)))
                    u,na=emu(*entries["affine",f],w)
                    assert u==(v if aff else 0)
                    count=0
                    if f=="exp":
                        u2,count=emu(*entries["nonlinear",f],w)
                        assert u2==(v if w<SIGN and 0x3f61a1b4<=zz<HI else 0),(a,hex(w),hex(u2),hex(v))
                        by["q+" if u2 else "q+:refusal"][count]+=1
                    assert not v or v==expected
                    obs[a,f,w]=(stage,np,na,count,aff,v)
                    by["phase:"+("accepted" if p0!=NO else stage)][np]+=1
                    by["affine:"+("hit" if u else "refusal")][na]+=1
                    rows.append([a,f,f"{w:08x}",stage,u!=0,f"{v:08x}",np,na,count,n])
            cand={f:bind(lib,"dc_"+f,1) for f in FN}
            for zz in sorted(boundary):
                for i in range(6):
                    f=backend(min(i,4))
                    w=input_w(zz,min(i,4))|(SIGN if i==5 else 0)
                    assert raw_z(w,f)==zz and num(w,f)==min(i,4)
                    u,k=emu(*entries["phase",f],w)
                    assert u==ph(zz)
                    v,n=emu(*entries["affine",f],w)
                    x=cand[f](w)
                    allow=((zz<0x3f61a1b4 and i>=2) or (zz>=0x3f61a1b4 and i==0))
                    assert v==(x if allow else 0)
                    q,p=0,0
                    if f=="exp":
                        q,p=emu(*entries["nonlinear",f],w)
                        assert q==(x if i==1 and zz>=0x3f61a1b4 else 0)
                    edges.append([a,f,f"{w:08x}",f"{x:08x}",f"{u:08x}",f"{v:08x}",f"{q:08x}",k,n,p])
        archive[a]={"both_probe_sections":sz,"relocations":rel,
                    "elf_sha256":digest(HERE/f"probe-{a}.elf"),"asm_sha256":digest(HERE/f"probe-{a}.s"),
                    "ir_sha256":digest(HERE/f"probe-{a}.ll"),"calls":{k:h.t.slim_hist(v) for k,v in by.items()}}
    central=load(HERE.parent/"central-budget/screen.py","dc_weights",
                 "aa275c653fbbf93dbae82e57238cb63612eecc4dd77358756fb59b6e1543260a")
    ratios={}
    def packpay(kind,stage,ph,af,nl,ok,v,n):
        if kind.startswith("gift_all"):
            return n if stage=="outside" else ph
        if kind=="charge_probe_and_historical_fallback":
            return af if ok and v else af+n
        return ph if v else ph+n
    sizes=(18960,20500)
    for kind,newsize in (("gift_all_outputs_at_measured_phase_cost_even_on_decline_and_free_outside_0B",0),
                         ("gift_all_outputs_at_measured_phase_cost_even_on_decline_and_free_outside_8KiB",8192),
                         ("gift_projection_only_but_charge_refused_historical_fallback",8192),
                         ("charge_probe_and_historical_fallback",8192)):
        s=math.prod((1+newsize/65536)/(1+r/65536) for r in sizes)**.25
        for (a,f),x in hist.items():
            w=central.measure(central.strata([(u,n) for u,(_,n) in x.items()]),f,lambda f,s:None)
            old=[v[1] for v in x.values()]
            new=[packpay(kind,*obs[a,f,u],n) for u,(_,n) in x.items()]
            want=meta["targets"][a]["lanes"][f]["per_source"]["50"]
            for i,pow in enumerate((.55,.30,.05)):
                base=math.fsum(w[:,i]*old)
                assert abs(base-want[i])<2e-11
                s*=(math.fsum(w[:,i]*new)/base)**(pow/6)
        ratios[kind]=s
    raw=("\n".join(json.dumps(r,separators=(",",":")) for r in rows)+"\n").encode("ascii")
    (HERE/"target.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    edge_raw=("\n".join(json.dumps(r,separators=(",",":")) for r in edges)+"\n").encode("ascii")
    (HERE/"target-edge.jsonl.gz").write_bytes(gzip.compress(edge_raw,mtime=0))
    out={"driver_sha256":digest(Path(__file__)),
         "host_receipt_sha256":digest(HERE/"check.json"),
         "isa":archive,"trace":{"rows":len(rows),"replays":2*len(rows)+sum(r[1]=="exp" for r in rows),
                 "plain_sha256":h.t.sha(raw),"gzip_sha256":digest(HERE/"target.jsonl.gz")},
         "edge_trace":{"rows":len(edges),"replays":2*len(edges)+sum(r[1]=="exp" for r in edges),
                       "plain_sha256":h.t.sha(edge_raw),"gzip_sha256":digest(HERE/"target-edge.jsonl.gz")},
         "development_proxy":ratios,"llvm":isa.llvm.llvm_version_info,
         "scope":"Companion ELF replay, not the pinned C frontend. Actual raw phase, all affine exits, and positive exp on q chart. Target declines end at marker; proxy target fallback charged historical same-word #50 only.",
         "wall_seconds":round(monotonic()-before,3)}
    store(HERE/"target.json",out)
    print("RV/M0+: ",{k:{j:(v["min"],v["max"]) for j,v in d["calls"].items()} for k,d in archive.items()})
    print(ratios)


if __name__=="__main__":
    verify()
