"""Generate standalone address/phase, guarded full outputs and unrounded companions."""
from collections import Counter,defaultdict
import gzip
import json
import struct
import sys
from time import monotonic
from test import FN, ISA, util
from design import HERE, N, LO, S, dig, make, encode, sha, save


def binding():
    p = HERE.parent/"scaled-carry"
    src = {"target.py":"a34e904f0cf4358f1cced62aac455fae6864d6a26cab1a1a65eeeb7721746154",
           "grid.py":"01b0886a75a369f249c7b141f105dc26e9db3dae75f39d819d28a5d94ddc5b5a"}
    assert all(sha(p/n)==v for n,v in src.items())
    sys.path.insert(0,str(p))
    spec = util.spec_from_file_location("scaled",p/"target.py")
    m = util.module_from_spec(spec)
    spec.loader.exec_module(m)
    h,isa,s = m.load()
    return h,isa,s | src


def ir(arch,tab,depth):
    text = []
    for name,rows in tab.items():
        typ,align = ("i8",1) if name=="m" else ("i32",4)
        init = ", ".join(f"{typ} {x}" for row in rows for x in row)
        text.append(f"@{name} = internal constant [{len(rows)*len(rows[0])} x {typ}] [{init}], align {align}")
    def put(s):
        v = "%v"+str(len(text))
        text.append(f"  {v} = {s}")
        return v
    def op(k,a,b):
        return put(f"{k} i32 {a}, {b}")
    def add(a,b):
        return op("add",a,b)
    def sub(a,b):
        return op("sub",a,b)
    def mul(a,b):
        return op("mul",a,b)
    def shr(a,b):
        return op("lshr",a,b)
    def sel(c,a,b):
        return put(f"select i1 {c}, i32 {a}, i32 {b}")
    def guard(c):
        name = "keep"+str(len(text))
        text.extend([f"  br i1 {c}, label %{name}, label %fail",name+":"])
    def end(v):
        text.extend([f"  ret i32 {v}","fail:","  ret i32 0","}"])
    def rd(name,j):
        if name=="m":
            q = put(f"getelementptr inbounds i8, ptr @m, i32 {j}")
            b = put(f"load i8, ptr {q}, align 1")
            return put(f"zext i8 {b} to i32")
        def read(i):
            q = put(f"getelementptr inbounds i32, ptr @{name}, i32 {i}")
            return put(f"load i32, ptr {q}, align 4")
        return [read(add(mul(j,len(tab[name][0])),k)) for k in range(len(tab[name][0]))]
    def hi(u,v):
        if arch=="rv32im":
            x,y = [put(f"sext i32 {z} to i64") for z in (u,v)]
            p = put(f"mul i64 {x}, {y}")
            q = put(f"lshr i64 {p}, 32")
            return put(f"trunc i64 {q} to i32")
        l,m = [op("and",z,65535) for z in (u,v)]
        x,y = [op("ashr",z,16) for z in (u,v)]
        t = add(mul(x,m),shr(mul(l,m),16))
        p = add(mul(l,y),op("and",t,65535))
        return add(mul(x,y),add(op("ashr",p,16),op("ashr",t,16)))
    for f,name in enumerate(FN):
        text.extend([f"define dso_local i32 @{name}_p(i32 %w) nounwind {{","entry:"])
        mag = op("and","%w",S-1)
        off = sub(mag,LO)
        guard(op("icmp ult",off,(8-int(f==2))*N))
        neg = shr("%w",31)
        if f==0:
            i = op("or",shr(off,19),op("shl",neg,7))
            a,b = rd("he",i)
            u = put(f"trunc i32 {a} to i16")
            p = add(b,mul(put(f"sext i16 {u} to i32"),"%w"))
        else:
            z = add(mag,N) if f==2 else mag
            a,b = rd("ha",sub(shr(z,23),122))
            p = add(b,mul(a,z))
        if depth==1:
            end(p)
            continue
        j = shr(p,26 if f==0 else 24)
        if f:
            d = rd("m",j)
            guard(op("icmp ne",d,0))
        t = op("xor",op("shl",p,6 if f==0 else 8),S)
        b0,b1,b2,b3 = rd("je" if f==0 else "ja",j)
        v = add(b0,hi(t,add(b1,hi(t,add(b2,hi(t,b3))))))
        if depth==2:
            end(v)
            continue
        if not f:
            base = op("and",a,0xffff0000)
            s = 8
        else:
            low = sub(1,shr(v,31))
            raw_base = op("shl",sub(sub(126,d),low),23)
            raw_s = sub(8,low)
            small = op("icmp ult",j,35)
            if f==2:
                direct = small
                base = sel(direct,raw_base,0x3f800000)
                base = op("or",base,op("and","%w",S))
                s = sel(direct,raw_s,add(6,d))
            else:
                high = op("icmp ugt",j,35)
                negative = op("icmp slt","%w",0)
                direct = put(f"and i1 {high}, {negative}")
                base = sel(direct,raw_base,sel(small,0x3f000000,0x3f800000))
                s = sel(direct,raw_s,sel(small,sub(add(8,d),neg),add(7,d)))
                subtract = put(f"xor i1 {negative}, {high}")
        unit = op("shl",1,s)
        guard(op("icmp uge",op("and",add(add(v,shr(unit,1)),8),sub(unit,1)),16))
        delta = shr(add(shr(v,sub(s,1)),1),1)
        out = add(base,delta)
        if f:
            out = (sel(direct,out,sub(base,delta)) if f==2 else sel(subtract,sub(base,delta),out))
        end(out)
    return "\n".join(text)+"\n"


def run():
    tic = monotonic()
    doc = json.loads((HERE/"host.json").read_bytes())
    for n,k in (("core.c","kernel"),("test.py","driver"),("design.json","design"),("host.jsonl.gz","trace")):
        assert doc[k]==sha(n)
    rows = list(map(json.loads,gzip.decompress((HERE/"host.jsonl.gz").read_bytes()).splitlines()))
    tab,_ = make()
    assert encode(tab)[0]==(HERE/"bank.bin").read_bytes()
    h,isa,src = binding()
    meta = {}
    for arch in ISA:
        evaluate = getattr(isa,h.ARCH[arch][3])
        for stage in (1,2,3):
            text = ir(arch,tab,stage)
            obj,asm = h.target_obj(isa,text,arch)
            entries = []
            for name in FN:
                pc,maps,sz,rel = isa.image(obj,name+"_p")
                entries.append((pc,maps))
            assert sum(v for k,v in sz.items() if k.startswith(".rodata"))== (2112 if stage==1 else 7488)
            counts = defaultdict(Counter)
            for row in rows:
                f,w,_,kind = row[:4]
                v,n = evaluate(*entries[f],(w,0))
                assert v == row[4+stage],(arch,stage,FN[f],hex(w),hex(v),hex(row[4+stage]))
                row.append(n)
                counts[FN[f]+":"+kind][n] += 1
            key = arch+"-"+str(stage)
            files = {}
            for ext,buf in ((".elf",obj),(".s",asm.encode("ascii"))):
                path = "stage-"+key+ext
                (HERE/path).write_bytes(buf)
                files[path] = dig(buf)
            meta[key] = {"sections":sz,"relocations":rel,"files":files,"ir":dig(text.encode()),
                         "paths":{k:h.slim_hist(v) for k,v in sorted(counts.items())}}
            print(key,sz,{k:(min(c),max(c)) for k,c in counts.items() if k.endswith((":hit",":outside"))})
    trace = "".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"probe.jsonl.gz").write_bytes(gzip.compress(trace,mtime=0))
    save("target.json",{"host":sha("host.json"),"driver":sha("target.py"),"helpers":src,"llvm":isa.llvm.llvm_version_info,
                        "columns":doc["columns"]+" rv1 rv2 rv3 m01 m02 m03","trace":sha("probe.jsonl.gz"),
                        "plain":dig(trace),"rows":len(rows),"calls":6*len(rows),"steps":meta,
                        "seconds":round(monotonic()-tic,3)})


if __name__=="__main__":
    run()
