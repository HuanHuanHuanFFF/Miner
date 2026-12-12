"""Full registered endpoint comparison. Outside and refused add old same-word charge."""
from collections import Counter
import gzip
import json
from pathlib import Path
import struct
from run import HERE,HI,LO,C,prev,sha,dump,stamp


def ir(tgt,table):
    vals=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",table))
    code=[f"@bank = internal constant [1024 x i32] [{vals}], align 4",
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
    def hi(x,y,signed=False):
        if tgt=="rv32im":
            kind=("s" if signed else "z")+"ext"
            a=put(f"{kind} i32 {x} to i64")
            b=put(f"{kind} i32 {y} to i64")
            p=put(f"mul i64 {a}, {b}")
            s=put(f"lshr i64 {p}, 32")
            return put(f"trunc i64 {s} to i32")
        a,b=rs(x,16),mask(x,65535)
        c,d=rs(y,16),mask(y,65535)
        t=add(mul(a,d),rs(mul(b,d),16))
        v=add(mul(b,c),mask(t,65535))
        h=add(mul(a,c),add(rs(t,16),rs(v,16)))
        if signed:
            h=op("sub",h,mask(x,ar(y,31)))
            h=op("sub",h,mask(y,ar(x,31)))
        return h
    z=op("sub","%w",LO)
    ok=op("icmp ult",z,1<<25)
    code.extend([f"  br i1 {ok}, label %active, label %out","active:"])
    m=op("or",mask("%w",8388607),8388608)
    x=sh(m,add(rs(z,23),5))
    p=op("xor",hi(x,C),-1)
    n=rs(op("xor",mul(x,C),-1),28)
    ptr=put(f"getelementptr inbounds i32, ptr @bank, i32 {sh(mask(rs(p,19),511),1)}")
    b=put(f"load i32, ptr {ptr}, align 4")
    p1=put(f"getelementptr inbounds i32, ptr {ptr}, i32 1")
    d=put(f"load i32, ptr {p1}, align 4")
    t=op("xor",sh(p,13),1<<31)
    v=add(ar(b,9),ar(mul(mask(b,511),ar(t,13)),15))
    h=add(p,ar(add(d,add(n,hi(t,v,True))),4))
    accept=op("icmp ne",mask(h,30),0)
    code.extend([f"  br i1 {accept}, label %good, label %miss","good:"])
    y=add(rs(h,5),0x37800000)
    code.extend([f"  ret i32 {y}","miss:","  ret i32 1","out:","  ret i32 0","}"])
    return "\n".join(code)+"\n"


def main():
    start=stamp()
    doc=json.loads((HERE/"host.json").read_bytes())
    assert all(sha((HERE/k).read_bytes())==v for k,v in doc["files"].items())
    rows=[list(r) for r in struct.iter_unpack("<III",gzip.decompress((HERE/"grid.u32le.gz").read_bytes()))]
    table=(HERE/"bank.bin").read_bytes()
    old,dev,pins=prev.src.host.history()
    helper,isa,src=prev.src.machine.helper()
    data={}
    for arch in dev.TGT:
        run=getattr(isa,helper.ARCH[arch][3])
        code=ir(arch,table)
        obj,asm=helper.target_obj(isa,code,arch)
        pc,maps,sizes,rel=isa.image(obj,"probe")
        assert sum(v for k,v in sizes.items() if k.startswith(".rodata"))==len(table)
        hist={k:Counter() for k in ("hit","miss","out")}
        for row in rows:
            y,n=run(pc,maps,row[0])
            assert y==row[2],(arch,hex(row[0]),hex(y),hex(row[2]))
            hist["hit" if y>1 else "miss" if y else "out"][n]+=1
            row.append(n)
        path=HERE/(arch+".s")
        path.write_bytes(asm.encode())
        data[arch]={"sizes":sizes,"histogram":hist,"relocations":rel,"asm":sha(path.read_bytes()),
                    "elf":sha(obj),"ir":sha(code.encode())}
        print(arch,sizes,hist)
    trace=gzip.compress(b"".join(struct.pack("<5I",*r) for r in rows),mtime=0)
    (HERE/"target.u32le.gz").write_bytes(trace)
    dump("target.json",{"start":start,"finish":stamp(),"host":sha((HERE/"host.json").read_bytes()),
         "target":sha(Path(__file__).read_bytes()),"helpers":src,"llvm":isa.llvm.llvm_version_info,
         "calls":2*len(rows),"trace":sha(trace),"targets":data})


if __name__=="__main__":
    main()
