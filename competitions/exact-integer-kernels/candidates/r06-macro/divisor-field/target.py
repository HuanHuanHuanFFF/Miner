"""Companion LLVM/ELF replay for the three field producers and complete return path."""
from collections import Counter
import gzip
from importlib import util
import json
from pathlib import Path
import struct
from types import SimpleNamespace
from run import HERE, anchors, sha, dump, time


def helpers():
    p=HERE.parent/"modular-rank-lift/common.py"
    assert sha(p.read_bytes())=="532800042611877a4fa3935d750454b5170f639db124972e6a352ec8dab6fd7d"
    spec=util.spec_from_file_location("mrl",p)
    h=util.module_from_spec(spec)
    spec.loader.exec_module(h)
    trace=h.t.TRACE
    assert sha(trace.read_bytes())=="be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    text=trace.read_text(encoding="utf-8")
    at="assert f == 0\n                w = u * v"
    assert text.count(at)==1
    # RV32IM M extension funct3 5 is DIVU; input divisor is always nonzero.
    text=text.replace(at,"assert f in (0,5)\n                w = u * v if not f else u//v")
    h.t.TRACE=SimpleNamespace(read_text=lambda **kw:text)
    try:
        isa=h.isa()
    finally:
        h.t.TRACE=trace
    return h.t,isa,{p.name:sha(p.read_bytes()) for p in (p,trace,h.HELPER)}


def ir(mode):
    body=", ".join(f"i32 {a}" for a in anchors())
    buf=[f"@anchor = internal constant [512 x i32] [{body}], align 4",
         "define dso_local i32 @probe(i32 %w) nounwind {","entry:"]
    def put(s):
        v="%t"+str(len(buf))
        buf.append("  "+v+" = "+s)
        return v
    def op(k,a,b):
        return put(f"{k} i32 {a}, {b}")
    def add(a,b): return op("add",a,b)
    def sub(a,b): return op("sub",a,b)
    def mul(a,b): return op("mul",a,b)
    def ls(a,b): return op("shl",a,b)
    def rs(a,b): return op("lshr",a,b)
    def ar(a,b): return op("ashr",a,b)
    def land(a,b): return op("and",a,b)
    w="%w"
    k=sub(land(rs(w,23),255),122)
    ok=op("icmp ult",k,9)
    buf.extend([f"  br i1 {ok}, label %good, label %out","good:"])
    m=op("or",land(w,8388607),8388608)
    x=ls(m,k)
    if mode=="direct":
        q=op("udiv",ls(m,8),ls(363409,sub(8,k)))
    elif mode=="fixed":
        t=rs(mul(rs(x,16),47274),18)
        adj=op("icmp uge",sub(x,mul(t,363409)),363409)
        q=add(t,put(f"zext i1 {adj} to i32"))
    else:
        assert mode=="nearby"
        q=rs(mul(rs(x,16),47275),18)
    neg=ar(w,31)
    h=op("xor",q,neg)
    addr=put(f"getelementptr inbounds i32, ptr @anchor, i32 {land(h,511)}")
    a=put(f"load i32, ptr {addr}, align 4")
    r0=sub(sub(ls(x,13),mul(q,2977044472)),1488522236)
    r=ar(add(sub(op("xor",r0,neg),neg),512),10)
    v=ar(r,5)
    z=add(r,rs(add(mul(v,v),2097152),22))
    g=rs(add(a,1024),11)
    u=add(mul(g,ar(z,11)),rs(mul(g,land(z,2047)),11))
    d=ar(add(u,256),9)
    p=add(add(a,d),118)
    c0=op("icmp ult",p,2147483776)
    c1=op("icmp ugt",land(p,255),235)
    c=put(f"or i1 {c0}, {c1}")
    buf.extend([f"  br i1 {c}, label %miss, label %goodret","goodret:"])
    result=add(ls(add(126,ar(h,9)),23),rs(p,8))
    buf.extend([f"  ret i32 {result}","miss:","  ret i32 1","out:","  ret i32 0","}"])
    return "\n".join(buf)+"\n"


def main():
    start=time()
    h,isa,src=helpers()
    raw=(HERE/"target-words.u32le.gz").read_bytes()
    assert sha(raw)==json.loads((HERE/"host.json").read_bytes())["files"]["target-words.u32le.gz"]
    rows=[list(x) for x in struct.iter_unpack("<IIII",gzip.decompress(raw))]
    cases={}
    for arch in ("rv32im","thumbv6m"):
        execute=getattr(isa,h.ARCH[arch][3])
        for mode in (("direct",) if arch=="rv32im" else ())+("fixed","nearby"):
            name=arch+"_"+mode
            text=ir(mode)
            obj,asm=h.target_obj(isa,text,arch)
            pc,maps,size,rel=isa.image(obj,"probe")
            assert sum(n for k,n in size.items() if k.startswith(".rodata"))==2048
            assert ("divu\t" in asm)==(mode=="direct")
            counts={key:Counter() for key in ("outside","fallback","hit")}
            for row in rows:
                expected=row[3 if mode=="nearby" else 2]
                got,n=execute(pc,maps,row[0])
                assert expected==got,(arch,mode,hex(row[0]),expected,got)
                counts[("outside" if not got else "fallback" if got==1 else "hit")][n]+=1
                row.append(n)
            path=HERE/(name+".s")
            path.write_bytes(asm.encode())
            print(name,counts,size)
            cases[name]={"path_histograms":counts,"size":size,"relocations":rel,"asm":sha(path.read_bytes()),
                         "elf":sha(obj),"ir":sha(text.encode())}
    raw=b"".join((json.dumps(r,separators=(",",":"))+"\n").encode() for r in rows)
    flow=HERE/"replay.jsonl.gz"
    flow.write_bytes(gzip.compress(raw,mtime=0))
    dump("target.json",{"started":start,"finish":time(),"host_sha256":sha((HERE/"host.json").read_bytes()),
        "driver":sha(Path(__file__).read_bytes()),"helpers":src,"llvm":isa.llvm.llvm_version_info,
        "columns":["word","ref","exact","near",*cases],"cases":cases,"replays":len(cases)*len(rows),
        "trace_sha256":sha(flow.read_bytes())})


if __name__=="__main__":
    main()
