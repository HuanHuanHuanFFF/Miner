"""Companion LLVM IR using signed-by-unsigned high multiplication, with Thumb-v6M split."""
from collections import Counter
import gzip
from importlib import util
import json
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
from bank import HERE,FN,K,S,stamp,sha,dump


def helper():
    sys.dont_write_bytecode=True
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
    text=text.replace(at,"assert f in (0,1,2,3)\n                w = (u*v if f==0 else "
            "((signed(u) if f in (1,2) else u)*(signed(v) if f==1 else v))>>32)")
    h.t.TRACE=SimpleNamespace(read_text=lambda **kw:text)
    try:
        isa=h.isa()
    finally:
        h.t.TRACE=trace
    return h.t,isa,{p.name:sha(p.read_bytes()) for p in (p,trace,h.HELPER)}


def ir(tgt,negative,table):
    values=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",table))
    buf=[f"@bank = internal constant [{len(table)//4} x i32] [{values}], align 4"]
    def put(t):
        r="%r"+str(len(buf))
        buf.append(f"  {r} = {t}")
        return r
    def op(k,a,b): return put(f"{k} i32 {a}, {b}")
    def add(a,b): return op("add",a,b)
    def sub(a,b): return op("sub",a,b)
    def mul(a,b): return op("mul",a,b)
    def rs(a,b): return op("lshr",a,b)
    def ar(a,b): return op("ashr",a,b)
    def sh(a,b): return op("shl",a,b)
    def mask(a,b): return op("and",a,b)
    def high(a,b):
        x=put(f"sext i32 {a} to i64")
        y=put(f"zext i32 {b} to i64")
        p=put(f"mul i64 {x}, {y}")
        h=put(f"lshr i64 {p}, 32")
        return put(f"trunc i64 {h} to i32")
    w="%w"
    for f,name in enumerate(FN):
        buf.extend([f"define dso_local i32 @{name}_r(i32 %w) nounwind {{","entry:"])
        ok=op("icmp eq",rs(w,23),383) if negative else op("icmp eq",rs(sh(w,1),24),127)
        buf.extend([f"  br i1 {ok}, label %active, label %out","active:"])
        idx=mask(rs(w,16),127)
        if negative:
            key=add(idx,f*129)
            base=K[2*f+1] if f!=2 else K[4]+S
        elif f==2:
            key=add(idx,4*129)
            base=add(K[4],mask(w,S))
        else:
            key=add(add(idx,2*f*129),mul(rs(w,31),129))
            sign=op("icmp slt",w,0)
            base=put(f"select i1 {sign}, i32 {K[2*f+1]}, i32 {K[2*f]}")
        p=put(f"getelementptr inbounds i32, ptr @bank, i32 {sh(key,1)}")
        def read(i):
            ptr=put(f"getelementptr inbounds i32, ptr {p}, i32 {i}")
            return put(f"load i32, ptr {ptr}, align 4")
        b=read(1)
        test=op("icmp ne",b,0)
        buf.extend([f"  br i1 {test}, label %body, label %miss","body:"])
        a=read(0)
        d=sub(read(2),a)
        if tgt=="rv32im":
            u=sh(w,16)
            v=add(a,high(d,rs(u,1)))
            raw=add(b,high(v,u))
        else:
            t=mask(w,65535)
            def split(c):
                return add(mul(t,ar(c,16)),rs(mul(t,mask(c,65535)),16))
            v=add(a,ar(split(d),1))
            raw=add(b,split(v))
        gate=op("icmp ne",mask(raw,224),0)
        buf.extend([f"  br i1 {gate}, label %accept, label %miss","accept:"])
        y=add(base,rs(raw,8))
        buf.extend([f"  ret i32 {y}","out:","  ret i32 0","miss:","  ret i32 1","}"])
    return "\n".join(buf)+"\n"


def main():
    start=stamp()
    t,isa,pins=helper()
    src=(HERE/"host.json").read_bytes()
    note=json.loads(src)
    assert all(sha((HERE/p).read_bytes())==h for p,h in note["inputs"].items())
    raw=(HERE/"host.u32le.gz").read_bytes()
    assert sha(raw)==note["grid"]
    rows=[list(r) for r in struct.iter_unpack("<5I",gzip.decompress(raw))]
    full=(HERE/"bank.bin").read_bytes()
    neg=b"".join(full[i*1032:(i+1)*1032] for i in (1,3,4))
    cases={}
    for tgt in ("rv32im","thumbv6m"):
        evaluate=getattr(isa,t.ARCH[tgt][3])
        for only in (0,1):
            key=tgt+("-negative" if only else "-paired")
            table=neg if only else full
            text=ir(tgt,only,table)
            obj,asm=t.target_obj(isa,text,tgt)
            calls=[]
            for f in FN:
                pc,maps,sizes,rel=isa.image(obj,f+"_r")
                calls.append((pc,maps))
            assert sum(v for k,v in sizes.items() if k.startswith(".rodata"))==len(table)
            hist={}
            for r in rows:
                f,w=r[:2]
                expected=r[3+only]
                y,n=evaluate(*calls[f],w)
                assert expected==y,(key,f,hex(w),expected,y)
                label=FN[f]+("-" if w&S else "+")+("out" if not y else "miss" if y==1 else "hit")
                hist.setdefault(label,Counter())[n]+=1
                r.append(n)
            path=HERE/(key+".s")
            path.write_bytes(asm.encode())
            print(key,sizes,{k:h for k,h in hist.items() if k.endswith("hit")})
            cases[key]={"sizes":sizes,"relocations":rel,"hist":hist,"asm":sha(path.read_bytes()),
                        "ir":sha(text.encode()),"elf":sha(obj)}
    flow=gzip.compress(b"".join(struct.pack("<9I",*r) for r in rows),mtime=0)
    (HERE/"target.u32le.gz").write_bytes(flow)
    dump("target.json",{"start":start,"finish":stamp(),"driver":sha(Path(__file__).read_bytes()),
          "helpers":pins,"host":sha(src),"llvm":isa.llvm.llvm_version_info,"columns":note["columns"]+list(cases),
          "trace":sha(flow),"replays":4*len(rows),"cases":cases})


if __name__=="__main__":
    main()
