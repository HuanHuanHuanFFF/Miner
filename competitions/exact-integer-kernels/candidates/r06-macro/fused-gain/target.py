"""Full endpoint replay and diagnostic prices."""
import gzip
import json
import math
from collections import Counter
from pathlib import Path
import struct
from run import HERE,LO,HI,old,sha,stamp,dump


def ir(tgt,table):
    vals=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",table))
    code=[f"@bank = internal constant [1536 x i32] [{vals}], align 4",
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
    def hi(x,y):
        if tgt=="rv32im":
            a=put(f"sext i32 {x} to i64")
            b=put(f"sext i32 {y} to i64")
            p=put(f"mul i64 {a}, {b}")
            s=put(f"lshr i64 {p}, 32")
            return put(f"trunc i64 {s} to i32")
        a,b=ar(x,16),mask(x,65535)
        c,d=ar(y,16),mask(y,65535)
        t=add(mul(a,d),rs(mul(b,d),16))
        v=add(mul(b,c),mask(t,65535))
        return add(mul(a,c),add(ar(t,16),ar(v,16)))
    z=op("sub","%w",LO)
    ok=op("icmp ult",z,1<<25)
    code.extend([f"  br i1 {ok}, label %active, label %out","active:"])
    ptr=put(f"getelementptr inbounds i32, ptr @bank, i32 {mul(rs(z,16),3)}")
    def rd(i):
        p=put(f"getelementptr inbounds i32, ptr {ptr}, i32 {i}")
        return put(f"load i32, ptr {p}, align 4")
    b,a,d=map(rd,range(3))
    x=sh("%w",10)
    l=op("sub",b,mul(mask(b,255),z))
    p=add(d,hi(x,add(a,hi(x,l))))
    accept=op("icmp ne",mask(p,30),0)
    code.extend([f"  br i1 {accept}, label %good, label %miss","good:"])
    y=add(rs(p,5),0x39800000)
    code.extend([f"  ret i32 {y}","miss:","  ret i32 1","out:","  ret i32 0","}"])
    return "\n".join(code)+"\n"


def price(report,doc,rows,history,dev):
    trace={w:(v,r,t) for w,y,v,r,t in rows}
    sizes={t:sum(report[t]["sizes"].values()) for t in dev.TGT}
    results={}
    for mode in ("dev","volume"):
        time,free=1.,1.
        groups={}
        for i,t in enumerate(dev.TGT):
            ws=history[t,"exp"]
            hit,miss=[max(report[t]["hist"][k]) for k in ("hit","miss")]
            used,inner={},{}
            per=[[] for k in range(4)]
            for w,(c,p) in ws.items():
                v,a,b=trace[w]
                n=(a,b)[i]
                if not v:
                    used[w]=c+n
                    continue
                j=(w-LO)>>17
                h=doc["hits"][j]/131072
                used[w]=inner[w]=(h*hit+(1-h)*(miss+c) if mode=="volume" else n+(c if v==1 else 0))
                per[j>>6].append((c,inner[w]))
            assert all(len(v)==64 for v in per)
            scores=[]
            for g,power in enumerate(dev.W):
                ref=math.fsum(c*p[g] for c,p in ws.values())
                full=math.fsum(used[w]*p[g] for w,(c,p) in ws.items())
                local=math.fsum(inner.get(w,c)*p[g] for w,(c,p) in ws.items())
                time*=(full/ref)**(power/6)
                free*=(local/ref)**(power/6)
                scores.append([ref,full,local])
            groups[t]={"groups":scores,"old":sum(ws[w][0] for w in inner)/256,
                         "new":sum(inner.values())/256,
                         "bins":[list(sum(s)/64 for s in zip(*v)) for v in per]}
            print(mode,t,groups[t]["new"],[round(r[1],3) for r in groups[t]["bins"]])
        results[mode]={"details":groups,"time":time,"gift_size_outside":free,
           "hypothetical_8KiB":time*math.prod(73728/(65536+dev.OLD[t]) for t in dev.TGT)**.25,
           "overlay":time*math.prod(1+sizes[t]/(65536+dev.OLD[t]) for t in dev.TGT)**.25}
        print("proxy",results[mode]["overlay"])
    return {"old_bytes":dev.OLD,"overlay_bytes":{t:sizes[t]+dev.OLD[t] for t in dev.TGT},
            "results":results,"scope":"Only exp changes; hard/tail unchanged. Per-word historical #50 plus "
            "marker for missed/outside. Volume uses whole stratum acceptance and largest observed probe "
            "cost per action, old representative constant."}


def main():
    start=stamp()
    raw=(HERE/"host.json").read_bytes()
    doc=json.loads(raw)
    assert all(sha((HERE/k).read_bytes())==v for k,v in doc["files"].items())
    rows=[list(r) for r in struct.iter_unpack("<III",gzip.decompress((HERE/"host.u32le.gz").read_bytes()))]
    table=(HERE/"bank.bin").read_bytes()
    history,dev,pins=old.src.host.history()
    helper,isa,source=old.src.machine.helper()
    out={}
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
        out[arch]={"sizes":sizes,"hist":hist,"relocations":rel,"asm":sha(path.read_bytes()),
                   "elf":sha(obj),"ir":sha(code.encode())}
        print(arch,sizes,hist)
    totals=price(out,doc,rows,history,dev)
    trace=gzip.compress(b"".join(struct.pack("<5I",*r) for r in rows),mtime=0)
    (HERE/"target.u32le.gz").write_bytes(trace)
    dump("target.json",{"start":start,"finish":stamp(),"host":sha(raw),"source":sha(Path(__file__).read_bytes()),
         "helpers":source,"llvm":isa.llvm.llvm_version_info,"calls":2*len(rows),"trace":sha(trace),"targets":out,
         "dev":pins,"price":totals})


if __name__=="__main__":
    main()
