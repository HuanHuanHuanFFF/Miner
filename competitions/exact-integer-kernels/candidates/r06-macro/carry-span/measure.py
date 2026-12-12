"""Negative exp host/target probes for the global Q5 carrier."""
import _ctypes
import ctypes as ct
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess as sp
from tempfile import TemporaryDirectory
from design import HERE,HI,LO,N,S,M,K,src,sha,stamp,dump

DRIVER=b"""
uint32_t sweep(uint32_t *hits){
    for(uint32_t i=0;i<33554432u;i++){
        uint32_t w=0xbf000000u+i;
        uint32_t a=span(w,0),b=span(w,1);
        if(!a || a!=b) return w;
        if(a>1u) ++hits[i>>17];
    }
    return 0;
}
uint32_t closed(uint32_t w){
    uint32_t y=span(w,0);
    return y>1u?y:eik_exp(w);
}
"""


def native(path,words,buf):
    assert all(sha((src.host.KIT/n).read_bytes())==v for n,v in src.host.PINS.items())
    table=("static const struct cell bank[4096]={\n"+",\n".join("{%du,%du}"%pair
                   for pair in struct.iter_unpack("<II",buf))+"};\n").encode()
    data=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",table)+DRIVER
    (HERE/"generated.c").write_bytes(data)
    cc=os.getenv("CC","gcc")
    env={**os.environ,**dict.fromkeys(("TEMP","TMP","TMPDIR"),str(path))}
    opts=["-std=c11","-O2","-ffreestanding","-fno-builtin","-fsanitize=undefined",
          "-fsanitize-undefined-trap-on-error","-shared"]
    if os.name!="nt": opts.append("-fPIC")
    so=path/("host.dll" if os.name=="nt" else "host.so")
    sp.run([cc,*opts,"-include",str(src.host.KIT/"eik.h"),str(src.host.KIT/"template.c"),
            "-x","c","-","-o",str(so)],input=data,cwd=path,env=env,check=True,timeout=15)
    lib=ct.CDLL(str(so))
    hits=(ct.c_uint32*256)()
    rows=[]
    try:
        def entry(k,n):
            fn=getattr(lib,k)
            fn.argtypes,fn.restype=[ct.c_uint32]*n,ct.c_uint32
            return fn
        lib.sweep.argtypes=[ct.POINTER(ct.c_uint32)]
        lib.sweep.restype=ct.c_uint32
        err=lib.sweep(hits)
        assert not err,hex(err)
        probe=entry("span",2)
        ref,closed=entry("eik_exp",1),entry("closed",1)
        for w in sorted(words):
            y=ref(w)
            a,b=probe(w,0),probe(w,1)
            assert a==b and (a<2 or a==y) and closed(w)==y,(hex(w),hex(a),hex(y))
            rows.append([w,y,a])
    finally:
        if os.name=="nt":_ctypes.FreeLibrary(lib._handle)
        else:_ctypes.dlclose(lib._handle)
    return rows,list(hits),{"cc":sp.check_output([cc,"--version"],env=env,cwd=path,
                                   text=True,timeout=8).splitlines()[0],"flags":opts}


def ir(tgt,table):
    vals=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",table))
    code=[f"@bank = internal constant [8192 x i32] [{vals}], align 4",
         "define dso_local i32 @probe(i32 %w) nounwind {","entry:"]
    def put(line):
        v="%r"+str(len(code))
        code.append(f"  {v} = {line}")
        return v
    def op(k,a,b):return put(f"{k} i32 {a}, {b}")
    def add(a,b):return op("add",a,b)
    def mul(a,b):return op("mul",a,b)
    def rs(a,b):return op("lshr",a,b)
    def ar(a,b):return op("ashr",a,b)
    def sh(a,b):return op("shl",a,b)
    def mask(a,b):return op("and",a,b)
    z=op("sub",HI,"%w")
    ok=op("icmp ult",z,4*M)
    code.extend([f"  br i1 {ok}, label %active, label %out","active:"])
    p=put(f"getelementptr inbounds i32, ptr @bank, i32 {sh(rs(z,13),1)}")
    b=put(f"load i32, ptr {p}, align 4")
    p1=put(f"getelementptr inbounds i32, ptr {p}, i32 1")
    d=put(f"load i32, ptr {p1}, align 4")
    x=add(b,mul(mask(b,1023),z))
    y=sh(z,9)
    if tgt=="rv32im":
        a=put(f"sext i32 {x} to i64")
        v=put(f"zext i32 {y} to i64")
        q=put(f"mul i64 {a}, {v}")
        s=put(f"lshr i64 {q}, 32")
        hi=put(f"trunc i64 {s} to i32")
    else:
        a,v=ar(x,16),mask(x,65535)
        c,e=rs(y,16),mask(y,65535)
        t=add(mul(a,e),rs(mul(v,e),16))
        m=add(mul(v,c),mask(t,65535))
        hi=add(mul(a,c),add(ar(t,16),rs(m,16)))
    out=add(hi,d)
    accept=op("icmp ne",mask(out,28),0)
    code.extend([f"  br i1 {accept}, label %good, label %miss","good:"])
    v=add(rs(out,5),K)
    code.extend([f"  ret i32 {v}","miss:","  ret i32 1","out:","  ret i32 0","}"])
    return "\n".join(code)+"\n"


def main():
    start=stamp()
    design=json.loads((HERE/"design.json").read_bytes())
    buf=(HERE/"bank.bin").read_bytes()
    assert sha(buf)==design["table"]
    old,dev,pins=src.host.history()
    words=set(old["rv32im","exp"])
    for i in range(4097):
        words.update(HI-i*N-t for t in (-1,0,1,N//4,N//2,3*N//4))
    # Every true output seam, both sides.
    from design import ordinate
    seams=[]
    for i in design["seams"]:
        a,b=i*N,(i+1)*N-1
        E=ordinate(a)[-1]
        while a+1<b:
            t=(a+b)//2
            if ordinate(t)[-1]==E:a=t
            else:b=t
        words.update(HI-b+k for k in range(-8,9))
        seams.append([i,HI-b,E])
    with TemporaryDirectory(dir=HERE) as tmp:
        rows,hits,cc=native(Path(tmp),words,buf)
    print("host",len(rows),sum(hits),[sum(hits[i:i+64]) for i in range(0,256,64)])
    h,isa,helper=src.machine.helper()
    results={}
    for tgt in dev.TGT:
        run=getattr(isa,h.ARCH[tgt][3])
        code=ir(tgt,buf)
        obj,asm=h.target_obj(isa,code,tgt)
        pc,maps,sizes,rel=isa.image(obj,"probe")
        assert sum(v for k,v in sizes.items() if k.startswith(".rodata"))==len(buf)
        counts={k:Counter() for k in ("hit","miss","out")}
        for r in rows:
            y,n=run(pc,maps,r[0])
            assert y==r[2],(tgt,hex(r[0]),y,r[2])
            counts["hit" if y>=2 else "miss" if y else "out"][n]+=1
            r.append(n)
        path=HERE/(tgt+".s")
        path.write_bytes(asm.encode())
        print(tgt,counts,sizes)
        results[tgt]={"sizes":sizes,"costs":counts,"relocations":rel,"asm":sha(path.read_bytes()),
                      "elf":sha(obj),"ir":sha(code.encode())}
    data=gzip.compress(b"".join(struct.pack("<5I",*r) for r in rows),mtime=0)
    (HERE/"trace.u32le.gz").write_bytes(data)
    dump("measure.json",{"start":start,"finish":stamp(),"host":cc,"exact_c":src.host.PINS,"dev":pins,
          "files":{p:sha((HERE/p).read_bytes()) for p in ("measure.py","design.py","core.c","generated.c",
                    "design.json","bank.bin","trace.u32le.gz")},"src_helper":sha(src.__file__ and
                    Path(src.__file__).read_bytes()),"helper":helper,"llvm":isa.llvm.llvm_version_info,
          "host_reference_words":len(rows),"host_fallbacks":sum(r[2]<2 for r in rows),
          "high_vs_split":4*M,"hits":hits,"seams":seams,"targets":results,"replays":len(rows)*2,
          "columns":["w","exact","candidate",*dev.TGT]})


if __name__=="__main__":
    main()
