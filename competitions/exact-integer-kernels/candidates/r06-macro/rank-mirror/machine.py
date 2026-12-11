"""Replay one-load implementations, including the exact 16-bit split of the final high limb."""
from collections import Counter,defaultdict
from importlib import util
import gzip
import json
import struct
import sys
from synth import HERE,ARCH,LO,S,M,O,sha,digest,base,save
from lift import MODES


def ir(arch,mode,tab):
    vals=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",tab))
    a=[f"@bank = internal constant [128 x i32] [{vals}], align 4",
       "define dso_local i32 @probe(i32 %w) nounwind {","entry:"]
    def put(s):
        v="%x"+str(len(a))
        a.append("  "+v+" = "+s)
        return v
    def op(k,u,v):
        return put(f"{k} i32 {u}, {v}")
    add=lambda u,v:op("add",u,v)
    sub=lambda u,v:op("sub",u,v)
    sh=lambda u,v:op("shl",u,v)
    sar=lambda u,v:op("ashr",u,v)
    shr=lambda u,v:op("lshr",u,v)
    mul=lambda u,v:op("mul",u,v)
    low=lambda u,b:op("and",u,(1<<b)-1)
    def guard(ok,label):
        a.extend([f"  br i1 {ok}, label %{label}, label %out",label+":"])
    def high(x,y):
        if arch=="rv32im":
            lo0=put(f"sext i32 {x} to i64")
            lo1=put(f"zext i32 {y} to i64")
            p=put(f"mul i64 {lo0}, {lo1}")
            q=put(f"lshr i64 {p}, 32")
            return put(f"trunc i64 {q} to i32")
        l,h=low(x,16),sar(x,16)
        j,k=low(y,16),shr(y,16)
        mid=add(mul(l,k),shr(mul(l,j),16))
        return add(add(mul(h,k),shr(mid,16)),sar(add(mul(h,j),low(mid,16)),16))
    z=sub("%w",LO)
    guard(op("icmp ult",z,M),"work")
    ptr=put(f"getelementptr inbounds i32, ptr @bank, i32 {shr(z,16)}")
    r=put(f"load i32, ptr {ptr}, align 4")
    guard(op("icmp ne",r,0),"live")
    t=sub(low("%w",16),32768)
    if mode=="factor":
        v=sub(sar(mul(t,sub(t,32)),15),sh(t,9))
        p=add(r,high(v,op("or",r,S)))
    else:
        e=6 if mode=="lift" else 0
        A=add(256<<e,low(shr(r,23-e),8+e))
        m=mul(A,t)
        u=sub(add(sh(low(r,23-e),1+e),sh(A,5)),m)
        n=sar(mul(sar(u,10+e),t),14-e)
        p=sub(r,sar(add(m,n),e))
    guard(op("icmp ne",op("and",p,224),0),"good")
    y=add(O,shr(p,8))
    a.extend([f"  ret i32 {y}","out:","  ret i32 0","}"])
    return "\n".join(a)+"\n"


def helper():
    p=HERE.parent/"raw-stair"
    m=(p/"SHA256SUMS")
    assert sha(m)=="a176b009228a02d2db28853730ddd2768c9bcb8055d38a82a37cbdb36950ace0"
    for row in m.read_text().splitlines():
        v,n=row.split(maxsplit=1)
        assert sha(p/n)==v
    sys.path.insert(0,str(p))
    try:
        s=util.spec_from_file_location("high_helper",p/"machine.py")
        h=util.module_from_spec(s)
        s.loader.exec_module(h)
        return h.helper()
    finally:
        sys.path.remove(str(p))


def run():
    h,isa,pins=helper()
    host=json.loads((HERE/"host.json").read_bytes())
    assert all(sha(n)==v for n,v in host["files"].items())
    data=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert digest(data)==host["plain"] and sha("host.jsonl.gz")==host["trace"]
    rows=list(map(json.loads,data.splitlines()))
    objs={}
    for arch in ARCH:
        sim=getattr(isa,h.ARCH[arch][3])
        for k,mode in enumerate(MODES):
            bank=(HERE/("center.bin" if k else "bank.bin")).read_bytes()
            assert len(bank)==512
            text=ir(arch,mode,bank)
            obj,asm=h.target_obj(isa,text,arch)
            pc,mp,sizes,rel=isa.image(obj,"probe")
            assert bank in b"".join(mp.values())
            hist=defaultdict(Counter)
            for r in rows:
                w=r[0]
                v,n=sim(pc,mp,w)
                assert v==r[3+k],(arch,mode,hex(w),v,r[3+k])
                reason="out"
                if LO<=w<LO+M:
                    active=struct.unpack_from("<I",bank,((w-LO)>>16)*4)[0]
                    reason="hit" if v else "guard" if active else "blank"
                hist[reason][n]+=1
                r.append(n)
            off,=struct.unpack_from("<I",obj,32)
            step,n=struct.unpack_from("<HH",obj,46)
            sec=[struct.unpack_from("<10I",obj,off+step*i) for i in range(n)]
            size=sum(x[5] for x in sec if x[2]&2)
            label=mode+"-"+arch
            blobs={label+".s":asm.encode("ascii"),label+".elf":obj}
            for n,b in blobs.items():
                (HERE/n).write_bytes(b)
            objs[label]={"ir":digest(text.encode()),"paths":dict(hist),"alloc":size,"sections":sizes,
                         "reloc":rel,"files":{n:digest(b) for n,b in blobs.items()}}
            print(label,size,{k:sorted(v) for k,v in hist.items()},flush=True)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("machine.py"),"host":sha("host.json"),"llvm":isa.llvm.llvm_version_info,
            "pins":pins,"objects":objs,"calls":len(rows)*6,"trace":sha("trace.jsonl.gz"),
            "plain":digest(raw),"columns":host["columns"]+" rv0 rv1 rv2 m0_0 m0_1 m0_2"}


if __name__=="__main__":
    save("target.json",run())
