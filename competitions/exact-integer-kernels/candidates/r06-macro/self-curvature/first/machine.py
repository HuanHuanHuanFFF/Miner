"""Standalone LLVM probes, identical arithmetic on RV and M0+. No oracle in ELF."""
from collections import Counter, defaultdict
import gzip
from importlib import util
import json
import re
import struct

from check import ARCH
from synth import BASE, HERE, M, MODES, digest, sha, save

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


def ir(mode,bank):
    data = ", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",bank))
    if mode == "positive":
        gate = """%z = add i32 %w, 0
  %top = lshr i32 %w, 23
  %inside = icmp eq i32 %top, 127"""
        index = """%bits = shl i32 %z, 9
  %idx = lshr i32 %bits, 23"""
    else:
        gate = """%mag = shl i32 %w, 1
  %exp = lshr i32 %mag, 24
  %inside = icmp eq i32 %exp, 127"""
        index = f"""%sign = ashr i32 %w, 31
  %ordered = xor i32 %sign, %w
  %z = sub i32 %ordered, {BASE}
  %idx = lshr i32 %z, 14"""
    return f"""@table = internal constant [{len(bank)//4} x i32] [{data}], align 4
define dso_local i32 @{mode}(i32 %w) nounwind {{
entry:
  {gate}
  br i1 %inside, label %work, label %fail
work:
  {index}
  %off = mul nuw i32 %idx, 3
  %r = getelementptr inbounds i32, ptr @table, i32 %off
  %b = getelementptr inbounds i32, ptr %r, i32 1
  %s = getelementptr inbounds i32, ptr %r, i32 2
  %H = load i32, ptr %r, align 4
  %C = load i32, ptr %b, align 4
  %A = load i32, ptr %s, align 4
  %i = and i32 %z, 16383
  %t = sub nsw i32 %i, 8192
  %a = ashr i32 %A, 7
  %b1 = mul nsw i32 %a, %t
  %v = ashr i32 %b1, 7
  %b2 = mul nsw i32 %v, %t
  %c2 = ashr i32 %b2, 10
  %c1 = mul nsw i32 %A, %t
  %u = add i32 %C, %c1
  %p = add i32 %u, %c2
  %test = and i32 %p, 114688
  %ok = icmp ne i32 %test, 0
  br i1 %ok, label %hit, label %fail
hit:
  %delta = lshr i32 %p, 17
  %y = add i32 %H, %delta
  ret i32 %y
fail:
  ret i32 0
}}
"""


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
    assert digest(raw)==json.loads((HERE/"design.json").read_bytes())["bank"]
    t,isa = binding()
    objects = {}
    for dual,mode in enumerate(MODES):
        bank = raw[:6144*(1+dual)]
        text = ir(mode,bank)
        for arch in ARCH:
            label = mode+"-"+arch
            elf,asm = t.target_obj(isa,text,arch)
            pc,maps,sizes,rel = isa.image(elf,mode)
            assert bank in maps.values() and sizes[".rodata"]==len(bank)
            sim = getattr(isa,t.ARCH[arch][3])
            fees = defaultdict(Counter)
            for row in calls:
                w = row[0]
                y,fee = sim(pc,maps,w)
                assert y==row[3+dual],(label,hex(w),hex(y),hex(row[3+dual]))
                active = ((w>>23)&255)==127 and (dual or w<1<<31)
                fee_type = "hit" if y else "reject" if active else "outer"
                fees[fee_type][fee]+=1
                row.append(fee)
            asm_head = asm.split(".Lfunc_end",1)[0]
            muls = len(re.findall(r"^\s*muls?\s",asm_head,re.MULTILINE))
            blobs = {label+".s":asm.encode("ascii"),label+".elf":elf}
            for n,blob in blobs.items():
                (HERE/n).write_bytes(blob)
            objects[label] = {"files":{k:digest(v) for k,v in blobs.items()},
                              "ir":digest(text.encode()),"relocations":rel,
                              "all_alloc":alloc(elf),"probe_sections":sizes,"static_mul":muls,
                              "cpu":list(t.ARCH[arch][:3]),"fees":dict(fees)}
            print(label,muls,sizes,dict(fees),flush=True)
    trace = "".join(json.dumps(row,separators=(",",":"))+"\n" for row in calls).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(trace,mtime=0))
    return {"driver":sha("machine.py"),"host":sha("host.json"),"bindings":PINS,
            "llvm":isa.llvm.llvm_version_info,"build":"O2 static small","objects":objects,
            "columns":host["columns"]+" "+" ".join(objects),
            "calls":len(calls)*len(objects),"trace":sha("trace.jsonl.gz"),"plain":digest(trace)}


if __name__ == "__main__":
    save("target.json",run())
