"""Exact rank as one low product plus a levelled, offset-normalized radix DAG."""

from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
from time import monotonic

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PREFIX = 0x3F900000
SPAN = 1 << 18
WIDTH = 1 << 12
FAN = 8

spec = importlib.util.spec_from_file_location("dag_reference", HERE.parent / "cyclic-rank/screen.py")
cyc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cyc)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(name, result):
    (HERE / name).write_bytes((json.dumps(result, indent=2) + "\n").encode("ascii"))


def emit_array(ty, name, entries):
    values = [f"{int(v)}u" for v in entries]
    rows = ["    " + ", ".join(values[i:i+12]) + ",\n" for i in range(0, len(values), 12)]
    return f"static const {ty} {name}[{len(values)}] = {{\n" + "".join(rows) + "};\n"


class Atlas:
    def __init__(self, width):
        assert width.bit_length() % 3 == 1
        self.width = width
        self.depth = (width.bit_length()-1)//3
        self.u = np.arange(width, dtype=np.int64)
        self.level = [{} for _ in range(self.depth)]
        self.level_shape = [[] for _ in range(self.depth)]
        self.meta = []
        self.patterns_per_lane = Counter()
        self.max_middle_residual = 0
        self.endpoint_product_max = 0
        self.corpus = hashlib.sha256()

    def add(self, fn, w, y):
        W = self.width
        assert len(y) == W+1
        self.corpus.update(struct.pack("<II", fn, w))
        self.corpus.update(y.tobytes())
        z = y.astype(np.int64)
        if fn in (1, 3):
            z ^= 0xffffffff
        assert np.diff(z).min() >= 0
        y0 = int(z[0])
        d = int(z[-1])-y0
        self.endpoint_product_max = max(self.endpoint_product_max, d*(W-1)+W//2)
        assert self.endpoint_product_max <= 0xffffffff
        r = z[:-1] - y0 - ((d*self.u+W//2)//W)
        assert r[0] == 0
        self.max_middle_residual = max(self.max_middle_residual, int(np.abs(r).max()))
        idx = np.zeros(W, dtype=np.int64)
        for dictionary, rows in zip(self.level, self.level_shape, strict=True):
            rs, ids = r.reshape(-1,FAN), idx.reshape(-1,FAN)
            v = rs[:,0].copy()
            relative = rs - v[:,None]
            # The first offset is zero. Child IDs and signed offsets are
            # canonical independently of the absolute residual of this slot.
            keys = np.concatenate((ids,relative),axis=1)
            new = np.empty(len(keys),dtype=np.int64)
            for i, tup in enumerate(map(tuple, keys.tolist())):
                k = dictionary.get(tup)
                if k is None:
                    k = dictionary[tup] = len(rows)
                    rows.append(tup)
                new[i] = k
            r,idx = v,new
        assert len(idx) == 1 and len(r) == 1 and r[0] == 0
        root = int(idx[0])
        self.meta.append((fn,w,y0,d,root))
        self.patterns_per_lane[fn] += 1

    def layout(self):
        info = []
        graph = []
        for k, shapes in enumerate(self.level_shape):
            child = np.array(shapes, dtype=np.int64)[:,:FAN]
            offset = np.array(shapes, dtype=np.int64)[:,FAN:]
            lo,hi = int(offset.min()),int(offset.max())
            db = (hi-lo).bit_length()
            ib = int(child.max()).bit_length()
            assert lo <= 0 <= hi
            vals = child*(1<<db)+offset-lo
            assert int(vals.max()) < 1<<(db+ib)
            # The leaf can do one load and a variable shift if eight of its
            # encoded deltas fit. Interior levels keep a single indexed load.
            packed = k == 0 and FAN*db <= 32
            bits = FAN*db if packed else db+ib
            nbits = next(b for b in (8,16,32) if b >= bits)
            if packed:
                vals = vals @ np.array([1 << (i*db) for i in range(FAN)],dtype=np.int64)
            graph.append(vals.flatten().tolist())
            info.append({
                "width":FAN**(k+1),
                "visited_occurrences":len(self.meta)*self.width//FAN**(k+1),
                "unique_offset_normalized_nodes":len(shapes),
                "offset_bounds":[lo,hi],"offset_bits":db,"child_id_bits":ib,
                "even_if_bitpacked_without_alignment_bytes":(len(shapes)*FAN*(db+ib)+7)//8,
                "layout_bytes":vals.size*nbits//8,
                "word_bits":nbits,"packed_leaf":packed,
            })
        N0 = len(self.meta)
        root_bits = (len(self.level_shape[-1])-1).bit_length()
        d_bits = max(row[3] for row in self.meta).bit_length()
        assert root_bits+d_bits<=32
        return graph, {
            "width":self.width, "tiles":N0, "census_exact_calls_including_right_endpoints":N0*(self.width+1),
            "counts_by_lane":dict(self.patterns_per_lane),"levels_leaf_first":info,
            "root_id_bits":root_bits,"slope_bits":d_bits,"raw_rows_sha256":self.corpus.hexdigest(),
            "maximum_abs_residual_in_rank_words":self.max_middle_residual,
            "maximum_runtime_product_then_bias":self.endpoint_product_max,
            "graph_payload_bytes":sum(i["layout_bytes"] for i in info),
            "bitpacked_same_graph_bytes_excluding_roots_and_anchors":sum(
                i["even_if_bitpacked_without_alignment_bytes"] for i in info),
            "roots_slopes_and_raw_anchors_bytes":N0*8,
        }


def decoder(nodes, meta, report, dialect):
    """Generate either valid C11 or its operation-equivalent LLVM companion."""
    levels = report["levels_leaf_first"]
    d_bits = report["slope_bits"]
    pack = [v for _f,_w,y0,d,g in meta for v in (y0,(g<<d_bits)|d)]
    if dialect == "c":
        s = emit_array("uint32_t", "rows", pack)
        for k, (n, v) in enumerate(zip(levels,nodes,strict=True)):
            s += emit_array(f"uint{n['word_bits']}_t", f"tree{k}", v)
        s += """static inline uint32_t lookup(uint32_t w, uint32_t lane)
{
    uint32_t base = (w & 0x7fffffffu) - 0x3f900000u;
    if (base >= 0x40000u) return 0u;
    uint32_t at = (lane << 7) + ((base >> 12) << 1);
    uint32_t t = base & 4095u;
    uint32_t m = rows[at+1];
"""
        s += f"    uint32_t g = m >> {d_bits};\n"
        s += f"    uint32_t y = rows[at] + ((((m & {(1<<d_bits)-1}u)*t) + 2048u) >> 12);\n"
        for k, l in reversed(list(enumerate(levels))):
            db,lo = l["offset_bits"],l["offset_bounds"][0]
            if l["packed_leaf"]:
                s += f"    uint32_t e{k} = (uint32_t)tree{k}[g] >> ({db}u*(t & 7u));\n"
            else:
                s += f"    uint32_t e{k} = tree{k}[(g << 3) + ((t >> {3*k}) & 7u)];\n"
            s += f"    y += (e{k} & {(1<<db)-1}u) - {-lo}u;\n"
            if k:
                s += f"    g = e{k} >> {db};\n"
        return s+"""    return y;
}

uint32_t dag_exp(uint32_t w)
{
    uint32_t v = lookup(w, w >> 31);
    return v ? v ^ (0u-(w>>31)) : 0u;
}

uint32_t dag_sigmoid(uint32_t w)
{
    uint32_t v = lookup(w, 2u+(w>>31));
    return v ? v ^ (0u-(w>>31)) : 0u;
}

uint32_t dag_tanh(uint32_t w)
{
    uint32_t v = lookup(w, 4u);
    return v ? v | (w & 0x80000000u) : 0u;
}
"""
    assert dialect == "ir"
    s = ""
    for name,bits,vals in [("rows",32,pack), *((f"tree{k}",l["word_bits"],nodes[k]) for k,l in enumerate(levels))]:
        s += (f'@{name} = internal constant [{len(vals)} x i{bits}] [' +
              ", ".join(f"i{bits} {v}" for v in vals) + f'], section ".rodata.{name}", align {bits//8}\n')
    # Specialize lanes before table addressing, matching the C inline shape.
    for name, lane in (("exp",0),("sigmoid",2),("tanh",4)):
        s += f"""define dso_local i32 @dag_{name}(i32 %w) nounwind {{
entry:
  %mag = and i32 %w, 2147483647
  %base = sub i32 %mag, {PREFIX}
  %in = icmp ult i32 %base, {SPAN}
  br i1 %in, label %work, label %outside
work:
  %lane0 = lshr i32 %w, 24
  %signbias = and i32 %lane0, 128
  %bits0 = lshr i32 %base, 12
  %bits1 = shl i32 %bits0, 1
  %laneoff = add i32 %bits1, {lane<<7}
  %at = add i32 %laneoff, {"0" if lane==4 else "%signbias"}
  %addr = getelementptr inbounds [{len(pack)} x i32], ptr @rows, i32 0, i32 %at
  %ap = getelementptr inbounds i32, ptr %addr, i32 1
  %a = load i32, ptr %addr, align 4
  %m = load i32, ptr %ap, align 4
  %t = and i32 %base, 4095
  %d = and i32 %m, {(1<<d_bits)-1}
  %m0 = mul i32 %d, %t
  %m1 = add i32 %m0, 2048
  %delta = lshr i32 %m1, 12
  %y4 = add i32 %a, %delta
  %g4 = lshr i32 %m, {d_bits}
"""
        for k,l in reversed(list(enumerate(levels))):
            db,lo,bits = l["offset_bits"],l["offset_bounds"][0],l["word_bits"]
            if not l["packed_leaf"]:
                s += f"""  %j{k} = lshr i32 %t, {3*k}
  %ix{k} = and i32 %j{k}, 7
  %off{k} = shl i32 %g{k+1}, 3
  %i{k} = add i32 %ix{k}, %off{k}
"""
            var = f"%g{k+1}" if l["packed_leaf"] else f"%i{k}"
            s += f"""  %in{k} = getelementptr inbounds [{len(nodes[k])} x i{bits}], ptr @tree{k}, i32 0, i32 {var}
  %l{k} = load i{bits}, ptr %in{k}, align {bits//8}
"""
            v = f"%l{k}"
            if bits < 32:
                s += f"  %wide{k} = zext i{bits} {v} to i32\n"
                v = f"%wide{k}"
            if l["packed_leaf"]:
                s += f"""  %u{k} = and i32 %t, 7
  %sh{k} = mul i32 %u{k}, {db}
  %word{k} = lshr i32 {v}, %sh{k}
"""
                v = f"%word{k}"
            s += f"""  %r{k} = and i32 {v}, {(1<<db)-1}
  %delta{k} = add i32 %r{k}, {lo}
  %y{k} = add i32 %y{k+1}, %delta{k}
"""
            if k:
                s += f"  %g{k} = lshr i32 {v}, {db}\n"
        sign = "and i32 %w, -2147483648" if lane==4 else "ashr i32 %w, 31"
        op = "or" if lane==4 else "xor"
        s += f"""  %s = {sign}
  %out = {op} i32 %y0, %s
  ret i32 %out
outside:
  ret i32 0
}}
"""
    return s


def gather(lib, ws, width):
    data = np.empty(width+1,dtype="<u4")
    atlas = Atlas(width)
    for fn,_e,w in ws:
        lib(fn,w,width+1,data.ctypes.data_as(cyc.ct.POINTER(cyc.WORD)))
        atlas.add(fn,w,data)
    return atlas


def main():
    assert sha((HERE.parent/"cyclic-rank/screen.py").read_bytes()) == "7dd85b1d6f4a59a6ceb736cca2357e5fe67bd06872cff48a14f7481ec3c37b96"
    start = monotonic()
    with cyc.build() as (ref,env):
        cases = {}
        # Fixed natural tiles from each exponent and all five projections.
        for W,per in ((512,64),(WIDTH,8)):
            a = gather(ref,cyc.words(W,per),W)
            _,cases[W] = a.layout()
            z = cases[W]
            print(W,{k:z[k] for k in ("tiles","graph_payload_bytes",
                "bitpacked_same_graph_bytes_excluding_roots_and_anchors","maximum_abs_residual_in_rank_words")},flush=True)
        a = gather(ref,((f,0,w) for f in range(5) for w in range(PREFIX,PREFIX+SPAN,WIDTH)),WIDTH)
        tables,r = a.layout()
        r["domain"] = [f"{PREFIX:08x}", f"{PREFIX+SPAN:08x}"]
        for dialect,filename in (("c","probe.c"),("ir","probe.ll")):
            b = decoder(tables,a.meta,r,dialect).encode("ascii")
            (HERE/filename).write_bytes(b)
            r[f"probe_{dialect}_sha256"] = sha(b)
        # Save a compact binary projection of exactly what went to the target.
        b = bytearray()
        for f,w,y0,d,root in a.meta:
            b.extend(struct.pack("<5I",f,w,y0,d,root))
        for table in tables:
            b.extend(struct.pack(f"<{len(table)}I",*table))
        (HERE/"bank.bin").write_bytes(b)
        r["bank_le_u32_sha256"] = sha(b)
    write_json("synth.json",{
        "scope":"one endpoint digital secant plus offset-normalized radix-8 graph, fixed complete natural rows",
        "generator_sha256":sha(Path(__file__).read_bytes()),
        "reference":env,"census":cases,"measured_bank":r,
        "elapsed_seconds":round(monotonic()-start,3),
    })


if __name__ == "__main__":
    main()
