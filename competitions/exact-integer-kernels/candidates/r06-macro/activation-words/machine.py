"""Same low-multiply arithmetic on both targets, two entries in each ELF."""
from collections import Counter,defaultdict
from importlib import util
import gzip
import json
import struct

from check import ARCH, PROBE
from synth import HERE,FN,PARAM,digest,sha,save

PINS = {"modular-rank-lift/common.py":"532800042611877a4fa3935d750454b5170f639db124972e6a352ec8dab6fd7d",
        "shared-forward/forward.py":"c21cc5db28c9d9e816eaa796a68651fde808911ce29067876d1cb143e46351af",
        "../r05-resume/quotient-map/trace.py":"be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"}


def binding():
    assert all(sha(HERE.parent/n)==v for n,v in PINS.items())
    p = HERE.parent/"modular-rank-lift/common.py"
    spec = util.spec_from_file_location("companion_shared",p)
    h = util.module_from_spec(spec)
    spec.loader.exec_module(h)
    return h.t,h.isa()


def ir(bank):
    data = ", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",bank))
    code = f"@table = internal constant [3072 x i32] [{data}], align 4\n"
    for f,name in enumerate(PROBE):
        q,k,r,prefix = PARAM[f]
        index = ("""%bits = shl i32 %w, 9
  %j = lshr i32 %bits, 23
  %idx = add i32 %j, 1024""" if f else """%bits = shl i32 %w, 8
  %mix = xor i32 %bits, %w
  %idx = lshr i32 %mix, 22""")
        end = ("""%sg = and i32 %w, 2147483648
  %y = or i32 %sg, %pout
  ret i32 %y""" if f else "ret i32 %pout")
        code += f"""define dso_local i32 @{name}(i32 %w) nounwind {{
entry:
  %mag = shl i32 %w, 1
  %e = lshr i32 %mag, 24
  %inside = icmp eq i32 %e, 127
  br i1 %inside, label %work, label %fail
work:
  {index}
  %off = shl i32 %idx, 1
  %r = getelementptr inbounds i32, ptr @table, i32 %off
  %r1 = getelementptr inbounds i32, ptr %r, i32 1
  %H = load i32, ptr %r, align 4
  %B = load i32, ptr %r1, align 4
  %i = and i32 %w, 16383
  %t = sub nsw i32 %i, 8192
  %upper = shl i32 %H, 13
  %A = ashr i32 %upper, 13
  %low = trunc i32 %B to i8
  %b = sext i8 %low to i32
  %v = mul nsw i32 %b, %t
  %d = ashr i32 %v, {k}
  %a = add nsw i32 %A, %d
  %step = mul nsw i32 %a, %t
  %p = add i32 %B, %step
  %test = and i32 %p, {(1<<q)-32768}
  %ok = icmp ne i32 %test, 0
  br i1 %ok, label %hit, label %fail
hit:
  %delta = lshr i32 %p, {q}
  %off1 = lshr i32 %H, {r}
  %base = add i32 %off1, {prefix}
  %pout = add i32 %base, %delta
  {end}
fail:
  ret i32 0
}}
"""
    return code


def alloc(obj):
    off, = struct.unpack_from("<I",obj,32)
    size,n,s = struct.unpack_from("<HHH",obj,46)
    sections = [struct.unpack_from("<10I",obj,off+i*size) for i in range(n)]
    names = obj[sections[s][4]:][:sections[s][5]]
    return {names[v[0]:].split(b"\0")[0].decode():v[5] for v in sections if v[2]&2}


def run():
    host = json.loads((HERE/"host.json").read_bytes())
    assert all(sha(n)==h for n,h in host["files"].items())
    assert sha("host.jsonl.gz")==host["trace"]
    data = gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert digest(data)==host["plain"]
    calls = list(map(json.loads,data.splitlines()))
    raw = (HERE/"bank.bin").read_bytes()
    assert digest(raw)==json.loads((HERE/"design.json").read_bytes())["table"]
    t,isa = binding()
    code = ir(raw)
    objects = {}
    for arch in ARCH:
        elf,asm = t.target_obj(isa,code,arch)
        entries = []
        for name in PROBE:
            pc,maps,sizes,rel = isa.image(elf,name)
            assert raw in maps.values() and sizes[".rodata"]==len(raw)
            entries.append((pc,maps))
        sim = getattr(isa,t.ARCH[arch][3])
        fees = defaultdict(Counter)
        for row in calls:
            f,w = row[:2]
            y,c = sim(*entries[f],w)
            assert y==row[4],(arch,f,hex(w),hex(y),hex(row[4]))
            group = "hit" if y else "reject" if (w>>23&255)==127 else "outer"
            fees[FN[f]+":"+group][c]+=1
            row.append(c)
        blobs = {arch+".s":asm.encode("ascii"),arch+".elf":elf}
        for n,b in blobs.items():
            (HERE/n).write_bytes(b)
        objects[arch] = {"files":{n:digest(b) for n,b in blobs.items()},
                         "relocations":rel,"all_alloc":alloc(elf),"sections":sizes,
                         "cpu":list(t.ARCH[arch][:3]),"fees":dict(fees)}
        print(arch,alloc(elf),dict(fees))
    trace = "".join(json.dumps(row,separators=(",",":"))+"\n" for row in calls).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(trace,mtime=0))
    return {"driver":sha("machine.py"),"host":sha("host.json"),"bindings":PINS,
            "llvm":isa.llvm.llvm_version_info,"build":"O2 static small","objects":objects,
            "columns":host["columns"]+" "+" ".join(ARCH),"ir":digest(code.encode()),
            "calls":2*len(calls),"trace":sha("trace.jsonl.gz"),"plain":digest(trace)}


if __name__ == "__main__":
    save("target.json",run())
