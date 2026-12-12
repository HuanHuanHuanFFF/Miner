"""Word-for-word local target companion with one IR for the two targets."""
from collections import Counter,defaultdict
from hashlib import sha256
import gzip
import json
import struct
from design import HERE,BASE,T,FN,COARSE,K,TARGET,ARCH,sha,save,machine,stamp


def ir(raw):
    text=""
    for f,name in enumerate(TARGET):
        block=raw[f*2040:(f+1)*2040]
        table=", ".join(f"i32 {n}" for n, in struct.iter_unpack("<I",block))
        op="sub" if f==2 else "add"
        text+=f"""@bank{f} = internal constant [510 x i32] [{table}], align 4
define dso_local i32 @{name}(i32 %w) nounwind {{
entry:
  %v = sub i32 %w, {BASE+T}
  %idx = lshr i32 %v, 15
  %inside = icmp ult i32 %idx, 255
  br i1 %inside, label %body, label %outer
body:
  %off = shl i32 %idx, 1
  %r = getelementptr inbounds i32, ptr @bank{f}, i32 %off
  %r1 = getelementptr inbounds i32, ptr %r, i32 1
  %b = load i32, ptr %r, align 4
  %d = load i32, ptr %r1, align 4
  %curv = and i32 %b, 511
  %step = mul i32 %curv, %w
  %L = {op} i32 %b, %step
  %slope = ashr i32 %L, 14
  %tmp = shl i32 %w, 17
  %t = ashr i32 %tmp, 17
  %p1 = mul i32 %slope, %t
  %delta = ashr i32 %p1, 10
  %plane = mul i32 %w, {COARSE[f]}
  %base = add i32 %plane, %d
  %p = add i32 %base, %delta
  %guard = and i32 %p, 224
  %ok = icmp ne i32 %guard, 0
  br i1 %ok, label %hit, label %miss
hit:
  %z = lshr i32 %p, 8
  %out = add i32 %z, {K[f]}
  ret i32 %out
miss:
  ret i32 1
outer:
  ret i32 0
}}
"""
    return text


def alloc(obj):
    pos,=struct.unpack_from("<I",obj,32)
    size,n,k=struct.unpack_from("<HHH",obj,46)
    h=[struct.unpack_from("<10I",obj,pos+i*size) for i in range(n)]
    s=obj[h[k][4]:][:h[k][5]]
    return {s[v[0]:].split(b"\0")[0].decode():v[5] for v in h if v[2]&2}


def run():
    start=stamp()
    src=json.loads((HERE/"host.json").read_bytes())
    assert all(sha(n)==v for n,v in src["files"].items())
    calls=[list(x) for x in struct.iter_unpack("<4I",gzip.decompress((HERE/"host.u32le.gz").read_bytes()))]
    t,isa,pins=machine.helper()
    raw=(HERE/"bank.bin").read_bytes()
    text=ir(raw)
    cases={}
    for arch in ARCH:
        elf,asm=t.target_obj(isa,text,arch)
        pcs=[]
        for f,fn in enumerate(TARGET):
            pc,maps,sizes,rel=isa.image(elf,fn)
            assert raw[2040*f:2040*(f+1)] in b"".join(maps.values())
            pcs.append((pc,maps))
        assert sum(v for k,v in sizes.items() if k.startswith(".rodata"))==len(raw)
        sim=getattr(isa,t.ARCH[arch][3])
        fees=defaultdict(Counter)
        for row in calls:
            f,w,y,z=row[:4]
            out,fee=sim(*pcs[f],w)
            assert out==z,(arch,f,hex(w),hex(out),hex(z))
            tag=["outer","miss","hit"][min(2,z)]
            fees[FN[f]+":"+tag][fee]+=1
            row.append(fee)
        files={arch+".s":asm.encode(),arch+".elf":elf}
        for path,data in files.items():
            (HERE/path).write_bytes(data)
        cases[arch]={"fees":dict(fees),"sections":sizes,"all_alloc":alloc(elf),"relocations":rel,
                     "triple_cpu_features":t.ARCH[arch][:3],"files":{n:sha(n) for n in files}}
        print(arch,alloc(elf),dict(fees))
    packed=b"".join(struct.pack("<6I",*r) for r in calls)
    (HERE/"target.u32le.gz").write_bytes(gzip.compress(packed,mtime=0))
    return {"start":start,"finish":stamp(),"driver":sha("target.py"),"host":sha("host.json"),
            "adapter":pins,"objects":cases,"ir":sha256(text.encode()).hexdigest(),
            "llvm":isa.llvm.llvm_version_info,"build":"O2 static small",
            "columns":"fn word template probe rv32im thumbv6m","calls":2*len(calls),
            "trace":sha("target.u32le.gz")}


if __name__=="__main__":
    save("target.json",run())
