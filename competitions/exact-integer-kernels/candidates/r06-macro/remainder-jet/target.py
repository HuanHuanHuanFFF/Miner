"""ELF32 companions, three separately compiled stopping depths. No external oracles in IR."""
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
from importlib import util
import json
from pathlib import Path
import struct
from time import monotonic

from design import HERE, LO, SIGN, BASE, sha, save
from check import dev, FN, ARCH, native, design


def tools():
    p = HERE.parent/"modular-rank-lift/common.py"
    assert sha(p) == "532800042611877a4fa3935d750454b5170f639db124972e6a352ec8dab6fd7d"
    spec = util.spec_from_file_location("isa_helper",p)
    h = util.module_from_spec(spec)
    spec.loader.exec_module(h)
    isa = h.isa()
    assert sha(h.t.TRACE) == "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    return h.t, isa, {t.name:sha(t) for t in (p,h.HELPER,h.t.TRACE)}


def module(mode):
    image = (HERE/"rows.bin").read_bytes()
    lines = []
    def table(n, data):
        data = ", ".join("i32 "+str(x) for x, in struct.iter_unpack("<I",data))
        lines.append(f"@{n} = internal constant [{data.count('i32')} x i32] [{data}], align 4")
    table("heads", image[:5120])
    if mode != 1:
        table("tails", image[5120:])
    def put(s):
        v = "%r"+str(len(lines))
        lines.append(f"  {v} = {s}")
        return v
    def op(k,a,b):
        return put(f"{k} i32 {a}, {b}")
    def sel(c,a,b):
        return put(f"select i1 {c}, i32 {a}, i32 {b}")
    def ret(x):
        lines.append(f"  ret i32 {x}")
    def branch(v,yes,no):
        lines.extend([f"  br i1 {v}, label %{yes}, label %{no}",yes+":"])
    def load(ptr,off,bits=32,s=True):
        q = put(f"getelementptr inbounds i8, ptr {ptr}, i32 {off}") if off else ptr
        v = put(f"load i{bits}, ptr {q}, align {bits//8}")
        return v if bits == 32 else put(f"{'sext' if s else 'zext'} i16 {v} to i32")
    def a(x,y):
        return op("add",x,y)
    def mul(x,y):
        return op("mul",x,y)
    def r(x):
        return op("ashr",x,15)
    def mask(x,k=32767):
        return op("and",x,k)
    for f, name in enumerate(FN):
        lines.extend([f"define dso_local i32 @jet_{name}(i32 %w) nounwind {{","entry:"])
        pos = op("sub",mask("%w",SIGN-1),LO)
        branch(op("icmp ult",pos,4194304),"body","decline")
        idx = op("lshr",pos,16)
        if f == 2:
            base = op("or",mask("%w",SIGN),BASE[4])
            idx = a(idx,256)
        else:
            base = sel(op("icmp slt","%w",0),BASE[2*f+1],BASE[2*f])
            idx = a(a(idx,128*f),op("shl",op("lshr","%w",31),6))
        h = put(f"getelementptr inbounds i8, ptr @heads, i32 {op('shl',idx,4)}")
        t = a(mask("%w",65535),-32768)
        n2 = a(load(h,8),mul(load(h,14,16),t))
        n1 = a(load(h,4),mul(r(n2),t))
        n0 = mul(r(n1),t)
        p = a(a(load(h,0),mul(load(h,12,16),t)),r(n0))
        branch(op("icmp uge",mask(a(p,4),255),8),"hit","decline" if mode == 1 else "lift")
        ret(a(base,op("lshr",p,8)))
        if mode != 1:
            lines.append("lift:")
            c = put(f"getelementptr inbounds i8, ptr @tails, i32 {op('shl',idx,3)}")
            v = a(load(c,2,16),r(mul(load(c,4,16),t)))
            for n in (n2,n1):
                v = a(a(mask(n),-16384),r(mul(v,t)))
            low = put(f"trunc i32 {p} to i8")
            z0 = op("shl",put(f"sext i8 {low} to i32"),15)
            z = a(a(r(mul(v,t)),mask(n0)),a(load(c,0,16),z0))
            upper = a(base,op("lshr",a(p,128),8))
            branch(op("icmp uge",a(z,64),128),"refined","decline" if mode == 2 else "last")
            ret(op("sub",upper,op("lshr",z,31)))
            if mode == 3:
                lines.append("last:")
                point = mul(load(c,6,16,False),a(mul(2,"%w"),1))
                ret(a(a(upper,-1),mask(op("lshr",point,15),1)))
        lines.append("decline:")
        ret(0)
        lines.append("}")
    return "\n".join(lines)+"\n"


def compile_one(t,isa,arch,mode,write):
    text = module(mode)
    obj, asm = t.target_obj(isa,text,arch)
    entries = {}
    for name in FN:
        pc,maps,sizes,rel = isa.image(obj,"jet_"+name)
        entries[name] = pc,maps
        assert sum(s for n,s in sizes.items() if n.startswith(".rodata")) == (5120 if mode==1 else 7680)
    payloads = {"elf":obj,"s":asm.encode("ascii")}
    hashes = {}
    for ext,b in payloads.items():
        fn = f"depth{mode}-{arch}.{ext}"
        hashes[fn] = sha256(b).hexdigest()
        if write:
            (HERE/fn).write_bytes(b)
    return entries, {"sections":sizes,"relocations":rel,"files":hashes,
                     "ir_sha256":sha256(text.encode("ascii")).hexdigest()}


def extra(d):
    for j,r in enumerate(d["rows"]):
        g,i = divmod(j,64)
        for sign in ((0,SIGN) if g == 4 else ((g & 1)*SIGN,)):
            start = (LO+(i<<16))|sign
            for k in (0,1,32767,32768,65534,65535,*r["cold_edges"]):
                yield FN[g//2],start+k
            for k,*_ in r["terminal"]:
                for r0 in (-1,0,1):
                    yield FN[g//2],start+k+r0
    for name in FN:
        for b in (LO,LO+4194304):
            for sign in (0,SIGN):
                yield name,(b-1)|sign
                yield name,b|sign


def run():
    start = monotonic()
    d = design()
    c = json.loads((HERE/"check.json").read_bytes())
    assert all(sha(n) == h for n,h in c["sources"].items())
    t,isa,sources = tools()
    hist,_ = dev()
    grid = {(f,w) for f in FN for w in hist[ARCH[0],f]}
    rows = {}
    with native() as lib:
        for f,w in sorted(set(extra(d))|grid):
            vals = [lib.one(w,FN.index(f),i) for i in (1,2,3)]
            y = getattr(lib,"eik_"+f)(w)
            layer = next((i+1 for i,v in enumerate(vals) if v),0)
            assert vals == [y if layer and layer <= i else 0 for i in (1,2,3)]
            assert y == lib.closed(w,FN.index(f))
            if (f,w) in grid:
                assert hist[ARCH[0],f][w][0] == y
            rows[f,w] = [f,f"{w:08x}",(f,w) in grid,layer,f"{y:08x}"]
    meta = {}
    for arch in ARCH:
        ev = getattr(isa,t.ARCH[arch][3])
        base = {}
        for mode in (1,2,3):
            ent, info = compile_one(t,isa,arch,mode,True)
            by = defaultdict(Counter)
            for (name,w),row in rows.items():
                pred,n = ev(*ent[name],w)
                layer = row[3]
                want = int(row[4],16) if layer and mode >= layer else 0
                assert pred == want, (arch,mode,name,hex(w),pred,want)
                by[name+":"+str(layer)][n] += 1
                row.append(n)
            info["path_prices"] = {k:t.slim_hist(v) for k,v in sorted(by.items())}
            base[mode] = info
        histo = defaultdict(Counter)
        for (name,w),row in rows.items():
            i,j,k = row[-3:]
            v = hist[arch,name][w][1] if row[2] else None
            row.append(v)
            histo["end_minus_probe_depth1_layer"+str(row[3])][k-i] += 1
            histo["end_minus_probe_depth2_layer"+str(row[3])][k-j] += 1
        meta[arch] = {"depth":base,"deltas":{k:t.slim_hist(c) for k,c in histo.items()}}
        print(arch,{n: (v["min"],v["max"]) for n,v in base[3]["path_prices"].items()})
    raw = "".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows.values()).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    out = {"host_sha256":sha("check.json"),"driver_sha256":sha("target.py"),
           "helper_sources":sources,"llvm":isa.llvm.llvm_version_info,
           "columns":"fn w dev level expected rv1 rv2 rv3 rv50 m01 m02 m03 m050",
           "trace_sha256":sha("trace.jsonl.gz"),"plain_sha256":sha256(raw).hexdigest(),
           "rows":len(rows),"dev_rows":len(grid),"replays_per_isa":len(rows)*3,
           "complete_last_stage_pairs":sum(q[3] == 3 for q in rows.values()),
           "targets":meta, "seconds":round(monotonic()-start,3)}
    save("target.json",out)
    print(out["rows"],out["complete_last_stage_pairs"],out["seconds"])


if __name__ == "__main__":
    run()
