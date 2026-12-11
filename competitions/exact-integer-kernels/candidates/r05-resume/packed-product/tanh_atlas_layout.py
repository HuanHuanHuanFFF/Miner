"""Local LLVM backend layouts of explicit, C-equivalent IR for the tanh atlas.

This is not a pinned Clang C compile. See the fixed-template host comparison.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

import llvmlite.binding as llvm
from layout import TARGETS, counts
from tanh_split import c_body

HERE = Path(__file__).resolve().parent
ATLAS_BODY = """define i32 @eik_tanh(i32 %w) nounwind {
entry:
  %u = sub i32 %w, 1056964608
  %j = lshr i32 %u, 12
  %in = icmp ult i32 %j, 2048
  br i1 %in, label %row, label %miss
row:
  %ptr = getelementptr inbounds [2048 x %pair], ptr @tanh_atlas, i32 0, i32 %j, i32 0
  %d = load i32, ptr %ptr, align 4
  %d6 = lshr i32 %d, 6
  %cls = and i32 %d6, 768
  %w4 = lshr i32 %w, 4
  %ws = and i32 %w4, 255
  %k = or i32 %cls, %ws
  %gp = getelementptr inbounds [2048 x %pair], ptr @tanh_atlas, i32 0, i32 %k, i32 1
  %gfull = load i32, ptr %gp, align 4
  %g = lshr i32 %gfull, 24
  %s = ashr i32 %d, 16
  %wf = shl i32 %w, 5
  %t0 = add i32 %d, %wf
  %t = sub i32 %t0, %g
  %p = mul i32 %s, %t
  %adj = sub i32 %p, 81920
  %r = shl i32 %adj, 12
  %ok = icmp ult i32 %r, 3623878656
  br i1 %ok, label %hit, label %miss
hit:
  %bp = getelementptr inbounds [2048 x %pair], ptr @tanh_atlas, i32 0, i32 %j, i32 1
  %tail = load i32, ptr %bp, align 4
  %delta = or i32 %tail, -16777216
  %high = lshr i32 %p, 20
  %b = add i32 %w, %delta
  %y = add i32 %b, %high
  ret i32 %y
miss:
  ret i32 0
}
"""


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def split_body(spec):
    blocks = ["""define i32 @eik_tanh(i32 %w) nounwind {
entry:
  %u = sub i32 %w, 1056964608
  %d = lshr i32 %u, 23
  %in = icmp eq i32 %d, 0
  br i1 %in, label %split0, label %miss
"""]
    for i,p in enumerate(spec):
        if i == len(spec)-1:
            blocks.append(f"split{i}:\n  br label %part{i}\n")
        else:
            blocks.append(f"""split{i}:
  %group{i} = icmp ult i32 %u, {p['stop']}
  br i1 %group{i}, label %part{i}, label %split{i+1}
""")
        b,q,f = p["row_bits"],p["q"],p["f"]
        gp = p["guard_fixed"]
        limit = ((1<<q)-2*gp) << (32-q)
        blocks.append(f"""part{i}:
  %ji{i} = lshr i32 %u, {b}
  %j{i} = add i32 %ji{i}, {p['index_delta']}
  %op{i} = getelementptr inbounds [2048 x %pair], ptr @tanh_atlas, i32 0, i32 %j{i}, i32 0
  %c{i} = load i32, ptr %op{i}, align 4
  %dx{i} = lshr i32 %c{i}, {18-b}
  %cl{i} = and i32 %dx{i}, {p['class_mask'] << (b-4)}
  %wx{i} = lshr i32 %w, 4
  %wi{i} = and i32 %wx{i}, {(1<<(b-4))-1}
  %ax{i} = or i32 %cl{i}, %wi{i}
  %ai{i} = add i32 %ax{i}, {p['atlas_start']}
  %ap{i} = getelementptr inbounds [2048 x %pair], ptr @tanh_atlas, i32 0, i32 %ai{i}, i32 1
  %a{i} = load i32, ptr %ap{i}, align 4
  %g{i} = lshr i32 %a{i}, 24
  %s{i} = ashr i32 %c{i}, 16
  %wf{i} = shl i32 %w, {f}
  %tp{i} = add i32 %c{i}, %wf{i}
  %t{i} = sub i32 %tp{i}, %g{i}
  %pr{i} = mul i32 %s{i}, %t{i}
  %r0{i} = sub i32 %pr{i}, {gp}
  %r{i} = shl i32 %r0{i}, {32-q}
  %ok{i} = icmp ult i32 %r{i}, {limit}
  br i1 %ok{i}, label %hit{i}, label %miss
hit{i}:
  %bp{i} = getelementptr inbounds [2048 x %pair], ptr @tanh_atlas, i32 0, i32 %j{i}, i32 1
  %tail{i} = load i32, ptr %bp{i}, align 4
  %db{i} = or i32 %tail{i}, -16777216
  %hi{i} = lshr i32 %pr{i}, {q}
  %by{i} = add i32 %w, %db{i}
  %out{i} = add i32 %by{i}, %hi{i}
  ret i32 %out{i}
""")
    blocks.append("miss:\n  ret i32 0\n}\n")
    return "".join(blocks)


def enumerate_paths(b):
    # These loops are acyclic. Preserve actual branch mnemonics/decisions so
    # the sharded layout doesn't treat a skipped arm as executed code.
    labels, ops = {}, []
    for line in b.splitlines():
        s = line.strip()
        if s.endswith(":"):
            labels[s[:-1]]=len(ops)
        elif re.match(r"^[a-z]",s):
            ops.append(s)
    paths = []

    def walk(pc, seen, dec):
        if pc in seen:
            raise ValueError("expected acyclic layout")
        inst = ops[pc]
        op = inst.split()[0]
        seen = (*seen,pc)
        if op in ("ret","pop") or inst == "bx\tlr":
            paths.append({
                "instructions": len(seen),
                "load_instructions_including_literals_and_spills": sum(
                    ops[i].split()[0] in {"lw","lbu","ldr","ldrb"} for i in seen),
                "mul": sum(ops[i].split()[0].startswith("mul") for i in seen),
                "branches": dec,
            })
        elif op in ("j","b"):
            walk(labels[inst.split()[-1]],seen,dec)
        elif op.startswith("b") and op not in ("bics","bic"):
            walk(pc+1,seen,(*dec,(inst,False)))
            walk(labels[inst.split()[-1]],seen,(*dec,(inst,True)))
        else:
            walk(pc+1,seen,dec)
    walk(0,(),())
    return paths


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--candidate", default="tanh-atlas", choices=("tanh-atlas","tanh-split"))
    args = ap.parse_args()
    name = args.candidate
    src = HERE / f"{name}.c"
    rep = json.loads(src.with_suffix(".json").read_text())
    assert sha(src) == rep["sha256"]
    s = src.read_text(encoding="ascii")
    if name == "tanh-atlas":
        logic = (HERE / "tanh-atlas.in.c").read_text(encoding="ascii").split("@TABLE@")[1]
        assert hashlib.sha256(logic.encode("ascii")).hexdigest() == (
            "dea414a64c4bca68677355a6abbf26b90155ced99914dc0dc95ab81ff6bde2bc")
        body = ATLAS_BODY
    else:
        logic = c_body(rep["partitions"])
        body = split_body(rep["partitions"])
    assert s.split("uint32_t eik_tanh(",1)[1] == logic.split("uint32_t eik_tanh(",1)[1]
    rows = [(int(a,16), int(b,16))
            for a,b in re.findall(r"\{0x([0-9a-f]{8})u,0x([0-9a-f]{8})u\}", s)]
    assert len(rows) == 2048
    atlas = ", ".join(f"%pair {{ i32 {a},i32 {b} }}" for a,b in rows)
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    receipt = {"candidate_sha256": sha(src),"llvm_version": list(llvm.llvm_version_info),
               "scope": "LLVM backend with equivalent explicit IR; no official C compiler or scoreboard",
               "target": {}}
    for arch,(triple,cpu,features) in TARGETS.items():
        tm = llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu,features=features,reloc="static",opt=2)
        data = (f'target triple = "{triple}"\n'
                f'target datalayout = "{tm.target_data}"\n%pair = type {{ i32, i32 }}\n'
                f'@tanh_atlas = internal constant [2048 x %pair] [{atlas}], align 4\n')
        m = llvm.parse_assembly(data+body)
        m.verify()
        opt = llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        opt.getModulePassManager().run(m,opt)
        a = tm.emit_assembly(m)
        prefix, core = a.split("eik_tanh:",1)
        core = "eik_tanh:" + core.split(".Lfunc_end0:",1)[0]
        # Show RV32 constant pool-to-table pointer too, without duplicating the atlas.
        if ".LCPI0_0:" in prefix:
            core = "\n".join(re.findall(r"\.LCPI\d+_\d+:\n\s+\.(?:long|word)\s+[^\n]+",prefix))+"\n"+core
        f = HERE / f"layout-{name}-{arch}.s"
        f.write_bytes(core.encode("ascii"))
        b = core[core.index("eik_tanh:"):]
        ops = re.findall(r"^\s+(mul\w*)\b",b,re.M)
        evidence = {"assembly":f.name,"assembly_sha256":sha(f)}
        if name=="tanh-atlas":
            assert len(ops)==1
            evidence |= {"one_mul":ops[0],**counts(b)}
        else:
            paths = enumerate_paths(b)
            assert len(paths)==7 and sorted(x["mul"] for x in paths) == [0,1,1,1,1,1,1], paths
            evidence |= {"paths":paths,"static_mul_slots":len(ops)}
        receipt["target"][arch] = evidence
    text = json.dumps(receipt,indent=2)+"\n"
    (HERE/f"layout-{name}.json").write_bytes(text.encode("ascii"))
    print(text,end="")


if __name__ == "__main__":
    main()
