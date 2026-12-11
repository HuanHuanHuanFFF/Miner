"""Companion probes for supplied row id, charging loads and the output seam."""
from collections import Counter
import gzip
from importlib import util
import json
import struct
from time import monotonic
from types import SimpleNamespace

from grid import HERE, sha, dig, save


def load():
    p = HERE.parent/"modular-rank-lift/common.py"
    assert sha(p) == "532800042611877a4fa3935d750454b5170f639db124972e6a352ec8dab6fd7d"
    spec = util.spec_from_file_location("target_helper",p)
    h = util.module_from_spec(spec)
    spec.loader.exec_module(h)
    path = h.t.TRACE
    assert sha(path) == "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    text = path.read_text(encoding="utf-8")
    for a,b in [("STOP, STACK, word\n","STOP, STACK, word[0]\n    r[11] = word[1]\n"),
                ("word, STACK, STOP | 1","word[0], STACK, STOP | 1\n    r[1] = word[1]"),
                ("assert f == 0\n                w = u * v",
                 "assert f in (0,1)\n                w = u*v if f==0 else (signed(u)*signed(v)) >> 32")]:
        assert text.count(a) == 1
        text = text.replace(a,b)
    h.t.TRACE = SimpleNamespace(read_text=lambda **kw:text)
    try:
        isa = h.isa()
    finally:
        h.t.TRACE = path
    return h.t,isa,{f.name:sha(f) for f in (p,h.HELPER,path)}


def ir(arch,degree,table):
    buf = ", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",table))
    code = [f"@rows = internal constant [{len(table)//4} x i32] [{buf}], align 4",
            "define dso_local i32 @seam(i32 %w, i32 %i) nounwind {","entry:"]
    def put(s):
        v = "%r"+str(len(code))
        code.append("  "+v+" = "+s)
        return v
    def op(k,x,y):
        return put(f"{k} i32 {x}, {y}")
    def mul(x,y):
        return op("mul",x,y)
    def add(x,y):
        return op("add",x,y)
    def high(x,y):
        a,b = [put(f"sext i32 {t} to i64") for t in (x,y)]
        v = put(f"mul i64 {a}, {b}")
        h = put(f"lshr i64 {v}, 32")
        return put(f"trunc i64 {h} to i32")
    p = put(f"getelementptr inbounds i32, ptr @rows, i32 {mul('%i',10)}")
    def rd(i,base=p):
        ptr = put(f"getelementptr inbounds i32, ptr {base}, i32 {i}")
        return put(f"load i32, ptr {ptr}, align 4")
    t = add(op("and","%w",4095),-2048)
    v = rd(degree-1)
    for j in range(degree-2,-1,-1):
        if arch == "rv32im":
            d = high(op("shl",t,20),v)
        else:
            a = mul(t,op("ashr",v,12))
            b = mul(t,op("and",v,4095))
            d = add(a,op("ashr",b,12))
        v = add(rd(j),d)
    ge = op("icmp uge","%w",rd(4))
    flag = op("xor",op("lshr","%w",31),put(f"zext i1 {ge} to i32"))
    q = put(f"getelementptr inbounds i32, ptr {p}, i32 {op('shl',flag,1)}")
    r = rd(5)
    if arch == "rv32im":
        T = op("shl",t,r)
        hi,lo = high(T,v),mul(T,v)
    else:
        h = add(mul(t,op("ashr",v,16)),op("ashr",mul(t,op("and",v,65535)),16))
        hi = op("ashr",h,op("sub",16,r))
        lo = op("shl",mul(t,v),r)
    borrow = put(f"zext i1 {op('icmp ult',lo,rd(7,q))} to i32")
    y = op("lshr",op("sub",add(rd(6,q),hi),borrow),flag)
    code.extend([f"  ret i32 {y}","}"])
    return "\n".join(code)+"\n"


def experiment():
    tic = monotonic()
    s = json.loads((HERE/"seams.json").read_bytes())
    for n,k in (("SEAMS.md","plan"),("seams.py","driver"),("grid.json","grid"),
                ("seam.c","kernel"),("seams.bin","table"),("seams.u32le.gz","gzip")):
        assert sha(n) == s[k]
    table = (HERE/"seams.bin").read_bytes()
    raw = gzip.decompress((HERE/"seams.u32le.gz").read_bytes())
    assert dig(raw) == s["truth_degree1_degree4"] and len(raw) == 12*s["words"]
    t,isa,helpers = load()
    stages = {}
    for a in t.ARCH:
        run = getattr(isa,t.ARCH[a][3])
        for depth in (1,4):
            key = a+"-"+str(depth)
            text = ir(a,depth,table)
            obj,asm = t.target_obj(isa,text,a)
            pc,maps,sz,rel = isa.image(obj,"seam")
            assert table in b"".join(maps.values())
            logs = bytearray()
            hist = Counter()
            wrong = 0
            for j,(exact,one,four) in enumerate(struct.iter_unpack("<III",raw)):
                i,r = divmod(j,4096)
                w = s["cells"][i]["start"]+r
                got,n = run(pc,maps,(w,i))
                assert got == (one if depth == 1 else four), (a,depth,i,hex(w),hex(got))
                wrong += got != exact
                hist[n] += 1
                logs.append(n)
            assert wrong == s["count_wrong_depth_1_and_4"][depth == 4]
            files = {}
            for suffix,buf in ((".elf",obj),(".s",asm.encode("ascii")),(".u8.gz",gzip.compress(logs,mtime=0))):
                name = "cost-"+key+suffix
                (HERE/name).write_bytes(buf)
                files[name] = dig(buf)
            stages[key] = {"files":files,"ir":dig(text.encode()),"sections":sz,"relocations":rel,
                           "hist":dict(hist),"divergent_from_exact":wrong}
            print(key,dict(hist),sz,wrong,flush=True)
    save("target.json",{"driver":sha("target.py"),"seams":sha("seams.json"),"helpers":helpers,
                        "llvm":isa.llvm.llvm_version_info,"steps":stages,"replays":s["words"]*4,
                        "seconds":round(monotonic()-tic,3)})


if __name__ == "__main__":
    experiment()
