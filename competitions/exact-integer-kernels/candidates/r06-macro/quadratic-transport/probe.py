"""C11 natural spans and raw->return LLVM companions. Parent archives only."""
from collections import Counter, defaultdict
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import platform
import struct
import subprocess as sp
from tempfile import TemporaryDirectory

from synth import HERE, PARENT, ARCH, FN, digest, jet
import check as ref
import target as tools


def cases(design, parent):
    points = set(parent)
    for k,r in enumerate(design["rows"]):
        g,i = divmod(k,64)
        for sign in ((0,jet.SIGN) if g==4 else ((g%2)*jet.SIGN,)):
            points.update((FN[g//2],sign+jet.LO+(i<<16)+j) for j in r["probe"])
    return sorted(points)


def native(design,parent):
    import _ctypes
    doc = json.loads((PARENT/"check.json").read_bytes())
    assert digest(ref.source()) == doc["source_test_tu_sha256"]
    source = (b"#include <stdint.h>\n" + (PARENT/"core.c").read_bytes().replace(
              b"/* BANK */",(PARENT/"bank.inc").read_bytes()) +
              b"\nuint32_t parent(uint32_t w,uint32_t f){return jet(w,f,3);}\n")
    flags = [*doc["flags"],"-Wall","-Wextra","-Werror"]
    meta = {"gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
            "flags":flags,"reference_tu_sha256":digest(source),"python":platform.python_version(),
            "platform":platform.platform(),"cpu":os.environ.get("PROCESSOR_IDENTIFIER","UNKNOWN")}
    spans,trace = {},[]
    with TemporaryDirectory(dir=HERE) as tmp:
        path = Path(tmp)
        dll = path/("host.dll" if os.name == "nt" else "host.so")
        (path/"parent.c").write_bytes(source)
        sp.run(["gcc",*flags,"parent.c",str(HERE/"verify.c"),"-o",str(dll)],
               cwd=tmp,timeout=45,check=True,
               env=os.environ | dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        lib = ct.CDLL(str(dll))
        try:
            u = ct.c_uint32
            lib.span.argtypes,lib.span.restype = [u,ct.POINTER(u)],u
            lib.parent.argtypes,lib.parent.restype = [u,u],u
            for g,key in enumerate((*jet.NAMES[:4],"tanh+","tanh-")):
                counts = (u*2)()
                first = lib.span(g,counts)
                assert not first,(key,hex(first))
                guarded = design["by_chart"][jet.NAMES[min(g,4)]][1]
                assert list(counts)==[2**22-guarded,guarded]
                spans[key] = list(counts)
            for name,w in cases(design,parent):
                expected = lib.parent(w,FN.index(name))
                old = parent.get((name,w))
                if old:
                    assert expected == (int(old[4],16) if old[3] else 0)
                hot,full = getattr(lib,"hot_"+name),getattr(lib,"full_"+name)
                for op in (hot,full):
                    op.argtypes,op.restype = [u],u
                a,b = hot(w),full(w)
                assert a in (0,b) and b==expected
                assert bool(b)==(jet.LO<=w&0x7fffffff<jet.LO+2**22)
                trace.append([name,f"{w:08x}",bool(old and old[2]),
                              1 if a else 2 if b else 0,f"{b:08x}"])
        finally:
            (_ctypes.FreeLibrary if os.name == "nt" else _ctypes.dlclose)(lib._handle)
    meta.update({"hot_cold":spans,"span":sum(map(sum,spans.values())),"wrong":0,
                 "pairs":len(trace),"dev_pairs":sum(r[2] for r in trace),
                 "parent_terminal_pairs":sum(r[3]==3 for r in parent.values())})
    assert meta["span"]==25165824 and meta["dev_pairs"]==20184 and meta["parent_terminal_pairs"]==402
    return meta,trace


def module(image,full):
    """Straight-line lowering of core.c in the parent's LLVM dialect."""
    lines = []
    def table(n,b):
        data = ", ".join("i32 "+str(x) for x, in struct.iter_unpack("<I",b))
        lines.append(f"@{n} = internal constant [{len(b)//4} x i32] [{data}], align 4")
    table("heads",image[:3840])
    if full:
        table("tails",image[3840:])
    def put(code):
        v = "%r"+str(len(lines))
        lines.append(f"  {v} = {code}")
        return v
    def op(k,a,b):
        return put(f"{k} i32 {a}, {b}")
    def add(a,b):
        return op("add",a,b)
    def mul(a,b):
        return op("mul",a,b)
    def shift(a,n=15):
        return op("ashr",a,n)
    def mask(a,b):
        return op("and",a,b)
    def branch(v,yes,no):
        lines.extend([f"  br i1 {v}, label %{yes}, label %{no}",yes+":"])
    def load(ptr,off,bits=16):
        q = put(f"getelementptr inbounds i8, ptr {ptr}, i32 {off}") if off else ptr
        v = put(f"load i{bits}, ptr {q}, align {bits//8}")
        return v if bits==32 else put(f"sext i16 {v} to i32")
    for f,name in enumerate(FN):
        lines.extend([f"define dso_local i32 @qt_{name}(i32 %w) nounwind {{","entry:"])
        pos = op("sub",mask("%w",jet.SIGN-1),jet.LO)
        branch(op("icmp ult",pos,4194304),"body","decline")
        idx = op("lshr",pos,16)
        if f==2:
            base = op("or",mask("%w",jet.SIGN),jet.BASE[4])
            idx = add(idx,256)
        else:
            c = op("icmp slt","%w",0)
            base = put(f"select i1 {c}, i32 {jet.BASE[2*f+1]}, i32 {jet.BASE[2*f]}")
            idx = add(add(idx,128*f),op("shl",op("lshr","%w",31),6))
        h = put(f"getelementptr inbounds i8, ptr @heads, i32 {mul(idx,12)}")
        t = add(mask("%w",65535),-32768)
        n1 = add(load(h,4,32),mul(load(h,10),t))
        n0 = mul(shift(n1),t)
        p = add(add(load(h,0,32),mul(load(h,8),t)),shift(n0))
        branch(op("icmp uge",mask(add(p,2),255),4),"hit","lift" if full else "decline")
        lines.append("  ret i32 "+add(base,op("lshr",p,8)))
        if full:
            lines.append("lift:")
            c = put(f"getelementptr inbounds i8, ptr @tails, i32 {op('shl',idx,3)}")
            v = add(load(c,4),shift(mul(load(c,2),t)))
            v = add(add(mask(shift(n1,3),4095),load(c,6)),shift(mul(v,t)))
            low = put(f"trunc i32 {p} to i8")
            z0 = op("shl",put(f"sext i8 {low} to i32"),15)
            z = add(add(add(z0,mask(n0,32767)),load(c,0)),shift(mul(v,t),12))
            upper = add(base,op("lshr",add(p,128),8))
            lines.append("  ret i32 "+op("sub",upper,op("lshr",z,31)))
        lines.extend(["decline:","  ret i32 0","}"])
    return "\n".join(lines)+"\n"


def dual(image,trace,parent_doc,emit):
    t,isa,sources = tools.tools()
    assert sources==parent_doc["helper_sources"] and list(isa.llvm.llvm_version_info)==parent_doc["llvm"]
    targets = {}
    for arch in ARCH:
        ev = getattr(isa,t.ARCH[arch][3])
        targets[arch] = {}
        for mode in ("hot","full"):
            full = mode=="full"
            ir = module(image,full)
            obj,asm = t.target_obj(isa,ir,arch)
            label = mode+"-"+arch
            emit(label+".elf",obj)
            emit(label+".s",asm.encode("ascii"))
            ent,by = {},defaultdict(Counter)
            for name in FN:
                pc,maps,sizes,rel = isa.image(obj,"qt_"+name)
                assert sum(s for n,s in sizes.items() if n.startswith(".rodata"))==(6400 if full else 3840)
                assert image[:3840] in b"".join(maps.values())
                if full:
                    assert image[3840:] in b"".join(maps.values())
                ent[name] = pc,maps
            for row in trace:
                name,w,_,level,y = row[:5]
                val,n = ev(*ent[name],int(w,16))
                want = int(y,16) if full or level==1 else 0
                assert val==want,(label,name,w,val,want)
                row.append(n)
                by[f"{name}:{level}"][n]+=1
            paths = {key:t.slim_hist(v) for key,v in sorted(by.items())}
            targets[arch][mode] = {"path_prices":paths,"sections":sizes,"relocations":rel,
                                    "ir_sha256":digest(ir.encode("ascii")),"elf_sha256":digest(obj)}
            print(label,sizes,{k:(v["min"],v["max"]) for k,v in paths.items()},flush=True)
    raw = "".join(json.dumps(r,separators=(",",":"))+"\n" for r in trace).encode()
    emit("trace.jsonl.gz",gzip.compress(raw,mtime=0))
    return {"helper_sources":sources,"llvm":isa.llvm.llvm_version_info,
            "columns":"fn w dev level expected_or_decline rv_hot rv_full m0_hot m0_full",
            "trace_plain_sha256":digest(raw),"replays":len(trace)*4,"targets":targets}
