"""LLVM companion translation. Both raw -> handoff or hot return and complete closure."""
from collections import Counter
from importlib import util
import gzip
import json
from pathlib import Path
import struct
import sys
from design import HERE, START, N, OFF, sha, stamp, dump


def helpers():
    sys.dont_write_bytecode=True
    p=HERE.parent/"divisor-field"
    pins={"target.py":"cd6a8e43c7422d7dcf138a2df2c43f1bb6a2f17847f94e5832b42428a4d118ad",
          "run.py":"909f2494a78dc6e383159f1bb539e252626e25a98644d9c32cee8a35e943df4c"}
    assert all(sha((p/n).read_bytes())==v for n,v in pins.items())
    sys.path.insert(0,str(p))
    spec=util.spec_from_file_location("df",p/"target.py")
    df=util.module_from_spec(spec)
    spec.loader.exec_module(df)
    sys.path.pop(0)
    t,isa,src=df.helpers()
    return t,isa,src|pins


def ir(buf,paired,whole):
    data=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",buf))
    text=[f"@cells = internal constant [{len(buf)//4} x i32] [{data}], align 4",
          "define dso_local i32 @probe(i32 %w) nounwind {","entry:"]
    def put(t):
        v="%r"+str(len(text))
        text.append("  "+v+" = "+t)
        return v
    def op(k,a,b): return put(f"{k} i32 {a}, {b}")
    def add(a,b): return op("add",a,b)
    def mul(a,b): return op("mul",a,b)
    def sh(a,b): return op("shl",a,b)
    def rs(a,b): return op("lshr",a,b)
    def ar(a,b): return op("ashr",a,b)
    def band(a,b): return op("and",a,b)
    w="%w"
    z=rs(sh(w,1),24) if paired else rs(w,23)
    ok=op("icmp eq",z,127)
    text.extend([f"  br i1 {ok}, label %active, label %outside","active:"])
    pos=add(w,OFF[0]-START)
    if paired:
        neg=op("sub",0xbfffffff+OFF[1]+513*N,w)
        choose=op("icmp slt",w,0)
        z=put(f"select i1 {choose}, i32 {neg}, i32 {pos}")
    else:
        z=pos
    addr=sh(rs(z,14),1)
    p=put(f"getelementptr inbounds i32, ptr @cells, i32 {addr}")
    h=put(f"load i32, ptr {p}, align 4")
    ptr=put(f"getelementptr inbounds i32, ptr {p}, i32 1")
    c=put(f"load i32, ptr {ptr}, align 4")
    b=rs(c,14)
    t=add(band(z,16383),-8192)
    a=add(rs(sh(add(h,32),9),15),131072)
    step=mul(t,a)
    prod=mul(ar(step,14),t)
    bt=add(b,step)
    hot=add(bt,ar(prod,10))
    accept=op("icmp ne",band(hot,0x1c000),0)
    text.extend([f"  br i1 {accept}, label %fast, label %slow","fast:"])
    y=add(h,ar(hot,17))
    text.extend([f"  ret i32 {y}","slow:"])
    if whole:
        eps=ar(add(sh(h,26),sh(add(b,-73728),9)),14)
        l=ar(add(mul(eps,t),131072),18)
        q=ar(add(prod,ar(mul(band(step,16383),t),14)),10)
        v=ar(add(mul(l,t),8388608),24)
        f=ar(add(mul(ar(mul(ar(q,3),t),14),21845),2097152),22)
        tilt=band(rs(mul(w,c),9),16)
        raw=op("sub",add(add(bt,-8184),add(add(l,q),add(v,f))),tilt)
        out=add(h,ar(raw,17))
        text.append(f"  ret i32 {out}")
    else:
        text.append("  ret i32 1")
    text.extend(["outside:","  ret i32 0","}"])
    return "\n".join(text)+"\n"


def main():
    start=stamp()
    t,isa,pins=helpers()
    src=(HERE/"host.json").read_bytes()
    meta=json.loads(src)
    assert all(sha((HERE/n).read_bytes())==h for n,h in meta["files"].items())
    rows=[list(r) for r in struct.iter_unpack("<6I",gzip.decompress((HERE/"host.u32le.gz").read_bytes()))]
    table=(HERE/"cells.bin").read_bytes()
    report={}
    for arch in ("rv32im","thumbv6m"):
        evaluate=getattr(isa,t.ARCH[arch][3])
        for paired in (0,1):
            buf=table if paired else table[:513*8]
            for whole in (0,1):
                key="-".join((arch,"paired" if paired else "positive","closed" if whole else "hot"))
                text=ir(buf,paired,whole)
                obj,asm=t.target_obj(isa,text,arch)
                pc,maps,sections,reloc=isa.image(obj,"probe")
                assert sum(v for k,v in sections.items() if k.startswith(".rodata"))==len(buf)
                counts={name:Counter() for name in ("outside","hot","cold")}
                for r in rows:
                    y,n=evaluate(pc,maps,r[0])
                    v=r[(2 if whole else 4)+paired]
                    assert v==y,(key,hex(r[0]),v,y)
                    label=r[4+paired]
                    counts["outside" if not label else "cold" if label==1 else "hot"][n]+=1
                    r.append(n)
                path=HERE/(key+".s")
                path.write_bytes(asm.encode())
                report[key]={"sections":sections,"relocations":reloc,"asm_sha256":sha(path.read_bytes()),
                             "object_sha256":sha(obj),"ir_sha256":sha(text.encode()),"paths":counts}
                print(key,sections,counts)
    body=gzip.compress(b"".join(struct.pack("<14I",*r) for r in rows),mtime=0)
    (HERE/"target.u32le.gz").write_bytes(body)
    dump("target.json",{"start":start,"finish":stamp(),"script":sha(Path(__file__).read_bytes()),
        "host":sha(src),"trace_sha256":sha(body),"columns":meta["columns"].split(",")+list(report),
        "probes":report,"helpers":pins,"llvm":isa.llvm.llvm_version_info,"replays":len(rows)*8})


if __name__=="__main__":
    main()
