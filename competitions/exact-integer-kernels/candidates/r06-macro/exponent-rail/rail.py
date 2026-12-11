"""Signed halfword barrel: one transform, true direct answers or exact chart states."""
from pathlib import Path
from importlib import util
import ctypes as ct, _ctypes, tempfile, subprocess, os
from collections import Counter,defaultdict
import json,sys,struct
from hashlib import sha256

HERE=Path(__file__).resolve().parent
def sha(b):
    return sha256(b).hexdigest()

def save(name,b):
    f=HERE/name
    if "--emit" in sys.argv:
        f.write_bytes(b)
    else:
        assert f.read_bytes()==b
    return sha(b)

p=HERE.parent/"policy-root/tree.py"
TREE="01e810dcc4400f5c334577d7a4baf752a18b09587ab1ac939fa5654cb42724b2"
assert sha(p.read_bytes())==TREE
s=util.spec_from_file_location("tree",p)
t=util.module_from_spec(s)
s.loader.exec_module(t)
t.ref.HERE=HERE
U,S,M=t.U,t.S,t.M
FN,ARCH=t.FN,t.ARCH
SPAN={"exp":(-16,7),"sigmoid":(-11,7),"tanh":(-12,4)}

def descriptor(f,i):
    lo,hi=SPAN[f]
    e=(i&255)-127
    neg=i>>8
    if lo<=e<hi:
        g,d=divmod(e-lo,4)
        return 7-d,0x88000000+(g<<28)
    if e==128:
        return 31,0x7f800000
    if f=="exp":
        if e>=hi:
            return 31,0x70000000
        return (-1-e-neg if e>=-25 else 31),0x01000000
    if f=="sigmoid":
        if e>=hi:
            return 31,0 if neg else 0x7f000000
        return (7-e-neg if e>=-24 else 31),0x7e000000
    if e>=hi:
        return 31,0x7f000000
    return 6,((i-1)<<24)%U

def table(f):
    tab=[]
    for i in range(256 if f=="tanh" else 512):
        k,b=descriptor(f,i)
        assert b%(1<<21)==0 and 0<=k<=31
        tab.append((k<<11)+(b>>21))
    return tab

def rail(f,w):
    i=w>>23
    if f=="tanh":
        i%=256
    k,b=descriptor(f,i)
    u=((M+w%M)<<7)-1
    return (b+1+((~u if i>=256 else u)>>k))%U

def mode(f,w):
    z=rail(f,w)
    i=w>>23
    e=(i&255)-127
    lo,hi=SPAN[f]
    if lo<=e<hi:
        g,d=divmod(e-lo,4)
        center=0x88000000+(g<<28)
        actual=(M+w%M)<<d
        if w>=S and f!="tanh":
            actual=1-actual
        assert z==center+actual and z>=S
        return "active",z
    assert z<S
    if e==128 and w%M:
        assert z>=0x7f800000
        return "nan",w|0x400000
    if e>=hi:
        assert f!="exp" or z>=0x70000000
        return "large",((0 if w>=S else (0x7f800000 if f=="exp" else 0x3f800000))
                        if f!="tanh" else 0x3f800000|(w&S))
    if f=="exp":
        if (z+127)&255==255:
            return "guard",0
        return ("tiny" if e<-25 else "micro"),0x3f7f0000+((z+127)>>8)
    if f=="tanh":
        return "tiny",w
    return ("tiny" if e<-24 else "micro"),z>>1

def csrc(f,close):
    name=("eik_" if close else "try_")+f
    hot=f"slow_{f}(w)" if close else "z"
    guard=f"slow_{f}(w)" if close else "0u"
    idx="(w>>23)&255u" if f=="tanh" else "w>>23"
    inf={"exp":"w>>31 ? 0u : 0x7f800000u","sigmoid":"w>>31 ? 0u : 0x3f800000u",
         "tanh":"(w&0x80000000u)|0x3f800000u"}[f]
    u="u" if f=="tanh" else "(u^(uint32_t)((int32_t)w>>31))"
    tail={"exp":f"""if (z>=0x70000000u) return w>>31 ? 0u : 0x7f800000u;
    z+=127u;
    if ((z&255u)==255u) return {guard};
    return 0x3f7f0000u + (z>>8);""","sigmoid":"return z>>1;",
          "tanh":"return (z>>1)|(w&0x80000000u);"}[f]
    return f"""uint32_t {name}(uint32_t w) {{
    uint32_t h=rail_{f}[{idx}];
    uint32_t u=(((w<<8)|0x80000000u)>>1)-1u;
    uint32_t z=(h<<21)+1u+(uint32_t)((int32_t){u}>>(h>>11));
    if ((int32_t)z<0) return {hot};
    if (z>=0x7f800000u) return (w&8388607u) ? w|0x400000u : ({inf});
    {tail}
}}
"""

def cfile(probes):
    out=""
    for f in FN:
        data=table(f)
        out+=f"static uint32_t slow_{f}(uint32_t);\n"
        out+=f"static const uint16_t rail_{f}[]={{\n"
        out+="".join("    "+",".join(map(str,data[j:j+16]))+",\n" for j in range(0,len(data),16))+"};\n"
        out+=csrc(f,True)
        if probes:
            out+=csrc(f,False)
    return out.encode()

def companion(f):
    tab=table(f)
    data=", ".join(f"i16 {a}" for a in tab)
    idx="%i = and i32 %e, 255" if f=="tanh" else "%i = add i32 %e, 0"
    u="%s = ashr i32 %w, 31\n  %a = xor i32 %u, %s" if f!="tanh" else "%a = add i32 %u, 0"
    lim=2139095040 if f=="exp" else 1065353216
    inf=(f"%ns = and i32 %w, -2147483648\n  %iv = or i32 %ns, {lim}" if f=="tanh" else
         f"%ns = icmp slt i32 %w, 0\n  %iv = select i1 %ns, i32 0, i32 {lim}")
    tail={"exp":"""%large = icmp uge i32 %z, 1879048192
  br i1 %large, label %sat, label %micro
sat:
  %neg = icmp slt i32 %w, 0
  %v = select i1 %neg, i32 0, i32 2139095040
  ret i32 %v
micro:
  %d = add i32 %z, 127
  %r = and i32 %d, 255
  %bad = icmp eq i32 %r, 255
  %q = lshr i32 %d, 8
  %o = add i32 %q, 1065287680
  %out = select i1 %bad, i32 0, i32 %o
  ret i32 %out""",
          "sigmoid":"%y = lshr i32 %z, 1\n  ret i32 %y",
          "tanh":"%y = lshr i32 %z, 1\n  %sign = and i32 %w, -2147483648\n  %o = or i32 %sign, %y\n  ret i32 %o"}[f]
    return f"""@table = internal constant [{len(tab)} x i16] [{data}], align 4
define dso_local i32 @try_{f}(i32 %w) nounwind {{
entry:
  %e = lshr i32 %w, 23
  {idx}
  %ptr = getelementptr inbounds i16, ptr @table, i32 %i
  %h16 = load i16, ptr %ptr, align 2
  %h = zext i16 %h16 to i32
  %x = shl i32 %w, 8
  %x1 = or i32 %x, -2147483648
  %x2 = lshr i32 %x1, 1
  %u = add i32 %x2, -1
  {u}
  %k = lshr i32 %h, 11
  %r0 = ashr i32 %a, %k
  %b = shl i32 %h, 21
  %b1 = add i32 %b, 1
  %z = add i32 %b1, %r0
  %hot = icmp slt i32 %z, 0
  br i1 %hot, label %work, label %outer
work:
  ret i32 %z
outer:
  %top = icmp uge i32 %z, 2139095040
  br i1 %top, label %quiet, label %direct
quiet:
  %frac = and i32 %w, 8388607
  %payload = icmp ne i32 %frac, 0
  {inf}
  %qnan = or i32 %w, 4194304
  %special = select i1 %payload, i32 %qnan, i32 %iv
  ret i32 %special
direct:
  {tail}
}}
"""

def edges(f):
    # Every end of every signed binade; exp one block per 256 fractional ticks.
    for i in range(512):
        a=i*M
        yield a
        yield a+M-1
        e=i%256-127
        if not (f=="exp" and -25<=e<=-17 or f=="sigmoid" and -24<=e<=-12):
            continue
        k,_=descriptor(f,i)
        # Test the two sides of every code change for exp, every rank change for sigmoid.
        step=1<<(k-7)
        if f=="exp":
            # A positive exp code changes at m=j*step+1, negative at m=j*step+1.
            # Guard region is one tick just below each half rank.
            l=(M-1)//step
            h=(2*M-1)//step
            for j in range(l,h+2):
                if j%256 not in (126,127,128,129):
                    continue
                for m in (j*step,j*step+1):
                    if M<=m<2*M:
                        yield a+m-M
        else:
            for m in range(M,2*M,step):
                yield a+m-M
                yield a+m-M+1

def alloc(obj):
    off,=struct.unpack_from("<I",obj,32)
    size,n=struct.unpack_from("<HH",obj,46)
    return sum(struct.unpack_from("<I",obj,off+j*size+20)[0] for j in range(n)
               if struct.unpack_from("<I",obj,off+j*size+8)[0]&2)

def main():
    dev=t.history()
    dec=t.tool.isa()
    save("front.c",cfile(False))
    src=(t.ref.KIT/"template.c").read_bytes()
    assert sha(src)==t.ref.REF["template.c"]
    suffix=src[src.index(b"/* ---- fallback:"):]
    if "--source" in sys.argv:
        (HERE/"entry.c").write_bytes(cfile(False)+suffix)
        return
    data={"driver":sha(Path(__file__).read_bytes()),"tree":TREE,"plan":sha((HERE/"PLAN.md").read_bytes()),
          "pins":t.PINS,"template":t.ref.REF,"source":sha(cfile(False)+suffix),
          "tested_supplemented":sha(cfile(True)+suffix),"llvm":dec.llvm.llvm_version_info,
          "targets":{},"host":{}}
    trace=bytearray()
    with tempfile.TemporaryDirectory(dir=HERE) as tmp,t.ref.oracle() as refs:
        folder=Path(tmp)
        dll=folder/"rail.dll"
        (folder/"host.c").write_bytes(cfile(True)+suffix)
        subprocess.run(["gcc","-O2","-std=c11","-ffreestanding","-fno-builtin","-fPIC",
            "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-shared",
            "-include",str(t.ref.KIT/"eik.h"),"host.c","-o",str(dll)],cwd=folder,
            env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp),check=True,timeout=25)
        lib=ct.CDLL(str(dll))
        try:
            for f,oracle in zip(FN,refs):
                cand,probe=[getattr(lib,name+f) for name in ("eik_","try_")]
                for fun in (cand,probe):
                    fun.restype,fun.argtypes=ct.c_uint32,[ct.c_uint32]
                words=sorted(set(dev[f])|set(edges(f))|{0x7f800001,0xff800001,0xffc12345})
                samples=[]
                paths=Counter()
                for w in words:
                    tag,y=mode(f,w)
                    actual=oracle(w)
                    assert cand(w)==actual and probe(w)==y,(f,hex(w),tag,hex(probe(w)),hex(y),hex(actual))
                    if tag not in ("guard","active"):
                        assert y==actual,(f,hex(w),tag,hex(y),hex(actual))
                    if w in dev[f]:
                        assert dev[f][w][0]==actual
                    paths[tag]+=1
                    samples.append((w,tag,y,actual))
                data["host"][f]={"raw":sha(json.dumps(samples).encode()),"path":dict(paths)}
                print(f,dict(paths),flush=True)
                for arch in ARCH:
                    ir=companion(f)
                    obj,asm=t.tool.t.target_obj(dec,ir,arch)
                    pc,maps,sizes,_=dec.image(obj,"try_"+f)
                    sim=getattr(dec,t.tool.t.ARCH[arch][3])
                    counted=defaultdict(Counter)
                    all_fees=bytearray()
                    for w,tag,y,_ in samples:
                        v,n=sim(pc,maps,w)
                        assert v==y,(f,arch,hex(w),hex(v),hex(y))
                        counted[tag][n]+=1
                        all_fees.append(n)
                        if w in dev[f]:
                            trace.append(n)
                    assert sizes[".rodata"]==2*len(table(f))
                    print(f,arch,alloc(obj),{k:list(r) for k,r in counted.items()},flush=True)
                    data["targets"][f+"/"+arch]={"alloc":alloc(obj),"sections":sizes,"elf":sha(obj),
                        "asm":sha(asm.encode()),"ir":sha(ir.encode()),"trace":sha(all_fees),
                        "counts":{k:dict(r) for k,r in counted.items()}}
        finally:
            _ctypes.FreeLibrary(lib._handle)
    data["dev_trace"]=save("fees.u8",bytes(trace))
    data["trace_order"]=[FN,ARCH,"sorted unsigned public-portfolio word"]
    save("result.json",(json.dumps(data,indent=1)+"\n").encode())

if __name__=="__main__":
    main()
