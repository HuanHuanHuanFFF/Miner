"""Companion IR for the C11 raw threshold trial; replay the emitted ELF."""
from collections import defaultdict
import json
import llvmlite.binding as llvm
from core import FN,HERE,TS,emit,shape,tracer,sha,dump,packed,unpacked


def companion(banks):
    text=[]
    for f,table in banks.items():
        lo,n,k=shape(f)
        data=", ".join("[4 x i32] ["+", ".join(f"i32 {a}" for a in row)+"]" for row in table)
        tiny,limit={
            "exp":("1065353216","%lim = select i1 %neg, i32 0, i32 2139095040"),
            "sigmoid":("1056964608","%lim = select i1 %neg, i32 0, i32 1065353216"),
            "tanh":("%w","%sn = and i32 %w, -2147483648\n  %lim = or i32 %sn, 1065353216")
        }[f]
        loads="\n".join(f"""  %{sym}p = getelementptr inbounds [128 x [4 x i32]], ptr @table_{f}, i32 0, i32 %j, i32 {idx}
  %{sym} = load i32, ptr %{sym}p, align 4""" for idx,sym in enumerate("ABCH"))
        text.append(f"""
@table_{f} = internal constant [128 x [4 x i32]] [{data}], section ".rodata.{f}", align 4
define dso_local i32 @try_{f}(i32 %w) nounwind {{
entry:
  %w2 = shl i32 %w, 1
  %a = lshr i32 %w2, 17
  %rho = and i32 %w, 31
  %v = add i32 %rho, %a
  %t = sub i32 %v, {lo}
  %u = sub i32 {n}, %t
  %q = mul i32 %t, %u
  %out = icmp slt i32 %q, 0
  br i1 %out, label %outside, label %inside
outside:
  %small = icmp slt i32 %t, 0
  br i1 %small, label %tiny, label %large
tiny:
  ret i32 {tiny}
large:
  %neg = icmp slt i32 %w, 0
  {limit}
  %isnan = icmp ugt i32 %w2, -16777216
  %quiet = or i32 %w, 4194304
  %final = select i1 %isnan, i32 %quiet, i32 %lim
  ret i32 %final
inside:
  %high = lshr i32 %q, {k}
  %lane = and i32 %high, 63
  %side = lshr i32 %w, 25
  %bit = and i32 %side, 64
  %j = or i32 %lane, %bit
{loads}
  %ax = mul i32 %A, %w
  %bax = add i32 %ax, %B
  %cq = mul i32 %C, %q
  %p = add i32 %bax, %cq
  %d = lshr i32 %p, 6
  %y = add i32 %H, %d
  ret i32 %y
}}
""")
    return "\n".join(text)


def main():
    banks=json.loads((HERE/"cells.json").read_bytes())
    host=json.loads((HERE/"host.json").read_bytes())
    assert sha(emit(banks))==host["source_sha256"]==sha((HERE/"trial.c").read_bytes())
    probes=unpacked("host.jsonl.gz",host["host_sha256"])
    ir=companion(banks)
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    helper=tracer()
    result={}
    for target,triple,cpu,feat,run in (
        (TS[0],"riscv32-unknown-none-elf","generic-rv32","+m,-c",helper.rv32),
        (TS[1],"thumbv6m-none-eabi","cortex-m0plus","",helper.thumb)
    ):
        tm=llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu,features=feat,opt=2,reloc="static",codemodel="small")
        mod=llvm.parse_assembly(ir)
        mod.triple=triple
        mod.data_layout=str(tm.target_data)
        mod.verify()
        pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(mod,pb)
        mod.verify()
        obj=tm.emit_object(mod)
        asm=tm.emit_assembly(mod).encode("ascii")
        (HERE/(target+".s")).write_bytes(asm)
        images={f:helper.image(obj,"try_"+f) for f in FN}
        paths=defaultdict(list)
        for entry in probes:
            f,w,truth,guess,kind=entry[:5]
            start,maps,sizes,reloc=images[f]
            got,n=run(start,maps,(w,0))
            assert got==guess,(target,f,hex(w),n,hex(guess),hex(got))
            paths[f+"/"+kind].append((w,got,n))
            entry.append(n)
        result[target]={"elf_sha256":sha(obj),"asm_sha256":sha(asm),"sections":sizes,"sum":sum(sizes.values()),
                        "relocations":reloc,"counts":{key:helper.aggregate(v) for key,v in sorted(paths.items())}}
        print(target,sum(sizes.values()),{k:(r["min"],r["max"]) for k,r in result[target]["counts"].items()})
    dump("machine.json",{"scope":"Uncertified hot trial, exact immediate branches; LLVM companion not contest frontend.",
        "source_sha256":host["source_sha256"],"llvm":llvm.llvm_version_info,"ir_sha256":sha(ir.encode("ascii")),
        "targets":result,"trace_sha256":packed("trace.jsonl.gz",probes),
        "columns":["f","word","truth","trial","path",*TS]})


if __name__=="__main__":
    main()
