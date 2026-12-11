"""Independent numerical witness and consistency audit of the frozen artifacts."""

from collections import Counter
from fractions import Fraction as F
import gzip
import json

from check import model, rows_and_graph
from restore import rebuild
from synth import HERE, PREFIX, WIDTH, sha, write_json


def positive_value(w):
    return ((w&0x7fffff)+0x800000)*F(2)**((w>>23)-150)


def true_exp_interval(w):
    x = positive_value(w)
    assert 0 < x < 2
    t = s = F(1)
    for i in range(1,25):
        t *= x/i
        s += t
    return s, s+t*x/25/(1-x/26)


def exact_rounding_cell(w, exact):
    lo,hi=true_exp_interval(w)
    p=positive_value(exact)
    a,b=(p+positive_value(exact-1))/2,(p+positive_value(exact+1))/2
    assert a<lo<hi<b
    return [str(a),str(b)]


def main():
    synth, check = [(HERE/n).read_bytes() for n in ("synth.json","check.json")]
    s, c = map(json.loads,(synth,check))
    assert c["synth_sha256"]==sha(synth)
    sources = rebuild()
    for n,b in sources.items():
        assert not (HERE/n).exists() or (HERE/n).read_bytes()==b
    z, why, first = c["target"], c["host"], c["host"]["first_unguarded_wrong_word"]
    name, *words = first
    w, approx, exact = (int(r,16) for r in words)
    assert name=="exp" and approx==exact+1
    cell = exact_rounding_cell(w,exact)
    even_w=0x3f900c00
    m=s["measured_bank"]
    meta,graph=rows_and_graph(sources["bank.bin"],m)
    out,lin=model(even_w,0,meta,graph,m["levels_leaf_first"])
    anchor,slope,root=meta[0]
    q,r=divmod(slope*(even_w-PREFIX),WIDTH)
    assert r==WIDTH//2 and q%2==0 and anchor+q+1==lin
    assert out==0x404534c2
    exact_rounding_cell(even_w,out)
    trace = (HERE/"trace.jsonl.gz").read_bytes()
    assert sha(trace)==z["trace_sha256"]
    rows = Counter()
    for row in gzip.decompress(trace).splitlines():
        a,f,w,y,n,b = json.loads(row)
        y,v = int(y,16),int(w,16)&0x7fffffff
        l,h = (int(i,16) for i in s["measured_bank"]["domain"])
        assert bool(y)==(l<=v<h)
        rows[a,f,"hit" if y else "outside",n]+=1
        if y and b is not None:
            rows[a,f,"paired"]+=1
            rows[a,f,"faster"]+=n<b
    assert sum(k for key,k in rows.items() if len(key)==4)==z["trace_rows"]
    for a,g in z["targets"].items():
        asm=(HERE/f"probe-{a}.s.gz").read_bytes()
        assert sha(asm)==g["compressed_assembly_sha256"]
        assert sha(gzip.decompress(asm))==g["assembly_sha256"]
        for f,h in g["functions"].items():
            for k in ("hit","outside"):
                for n,m in h["paths"][k]["hist"].items():
                    assert rows[a,f,k,int(n)]==m
            assert rows[a,f,"paired"]==h["same_word_hits"]
            assert rows[a,f,"faster"]==h["same_word_hit_faster"]
    sizes = {}
    for mode,d in s["census"].items():
        ls = d["levels_leaf_first"]
        b = sum((n["unique_offset_normalized_nodes"]*(8*n["child_id_bits"]+
                 7*n["offset_bits"])+7)//8 for n in ls)
        # All edges reuse one uniform-width global child ID for this level.
        # Removing known zero-offset slots still does not help enough; the
        # 64-input level by itself uses this many bytes even at zero offset cost.
        assert ls[1]["width"]==64 and ls[1]["child_id_bits"]==8
        id_bytes = ls[1]["unique_offset_normalized_nodes"]*8
        assert id_bytes>65536 and b>65536
        sizes[mode]={"bitpacked_still_dense_omit_first_offset_bytes":b,
                     "one_64_input_level_8_ids_per_node_even_with_free_offsets_bytes":id_bytes}
    result = {
        "status":"PASS","source_and_trace_scope":"frozen source regeneration + trace, not official C/QEMU",
        "synth_sha256":sha(synth),"check_sha256":sha(check),"trace_sha256":sha(trace),
        "persistent_counters":why["counters"],"witness":first,
        "witness_method":"24 positive rational Taylor terms after the constant and a geometric remainder",
        "witness_correct_output_exact_midpoints":cell,
        "changing_only_predictor_tie_rounding": {
            "input":f"{even_w:08x}","keep_half_up_correct":f"{out:08x}",
            "use_ties_even_with_unchanged_dag_incorrect":f"{out-1:08x}"},
        "conditional_dense_layout_sizes":sizes,
    }
    write_json("audit.json",result)
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
