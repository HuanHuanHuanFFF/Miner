"""Native GIMPLE/call-shape audit plus RV32IM/M0+ ABI discriminator."""
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

import llvmlite.binding as llvm

from build import HERE, PARENT, PIN, sha
from check import HEADER, HEADER_SHA

ABI_IR="""@row = external constant i8
declare i32 @cold_mt(ptr, i32, i32, i32)
declare i32 @cold_finish(i32, i32, i32, i32)

define i32 @before(i32 %w, i32 %v, i32 %base) nounwind {
entry:
  %a = and i32 %v, 254
  %hot = icmp ne i32 %a, 0
  br i1 %hot, label %fast, label %slow
fast:
  ret i32 %base
slow:
  %x = shl i32 %w, 9
  %u = shl i32 %w, 1
  %hi = lshr i32 %u, 24
  %s = sub i32 %hi, 118
  %d = call i32 @cold_mt(ptr @row, i32 %v, i32 %x, i32 %s)
  %y = add i32 %base, %d
  ret i32 %y
}

define i32 @after(i32 %w, i32 %v, i32 %base) nounwind {
entry:
  %a = and i32 %v, 254
  %hot = icmp ne i32 %a, 0
  br i1 %hot, label %fast, label %slow
fast:
  ret i32 %base
slow:
  %y = tail call i32 @cold_finish(i32 %w, i32 %v, i32 %base, i32 0)
  ret i32 %y
}
"""


def emit_abi():
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    ans={}
    for name,triple,cpu,features in (
        ("rv32im","riscv32-unknown-elf","generic-rv32","+m,-c"),
        ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus",""),
    ):
        tm=llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu,features=features,opt=2,reloc="static",codemodel="small")
        mod=llvm.parse_assembly(ABI_IR)
        mod.triple=triple
        mod.data_layout=str(tm.target_data)
        mod.verify()
        pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(mod,pb)
        a=tm.emit_assembly(mod)
        p=HERE/f"abi-{name}.s"
        p.write_bytes(a.encode("ascii"))
        ans[name]={"file":p.name,"sha256":sha(p.read_bytes())}
    return {"scope":"ABI-only replayable skeleton, not the #50 or candidate target C layout",
            "llvm":list(llvm.llvm_version_info),"record":ans}


def parse_tree(s):
    p=re.split(r"^;; Function ",s,flags=re.M)[1:]
    answer={}
    for body in p:
        n=body.split()[0]
        if n.startswith(("eik_","t_eik_","cfg_","t_mt","t_pd2","t_drj","t_exp_","th_sdecb_")):
            answer[n]={
                "basic_blocks":len(re.findall(r"^\s*<bb \d+>",body,re.M)),
                "phis":len(re.findall(r"^\s*# [^\n]* PHI <",body,re.M)),
                "forwards_to":re.findall(
                    r"^\s+\w+\s+=\s+(t_eik_\w+|cfg_\w+|th_sdecb_r|t_mt)\s*\(",body,re.M),
            }
    return answer


def parse_x64(s):
    out={}
    for m in re.finditer(r"^[ \t]*\.seh_proc[ \t]+(\S+)\n(.*?)^[ \t]*\.seh_endproc",s,re.M|re.S):
        n,part=m.groups()
        if not n.startswith(("eik_","t_eik_","cfg_","t_mt","t_pd2","t_drj","t_exp_","th_sdecb_")):
            continue
        out[n]={
            "save_registers":re.findall(r"\.seh_pushreg\s+(%\w+)",part),
            "stackalloc_bytes":[int(k) for k in re.findall(r"\.seh_stackalloc\s+(\d+)",part)],
            "calls":re.findall(r"^\s*call\s+([^\n]+)",part,re.M),
            "unsigned_divisions":len(re.findall(r"^\s*div[qwlb]?\s",part,re.M)),
            "other_symbol_jumps":re.findall(r"^\s*jmp\s+([A-Za-z_]\w*(?:\.\w+)*)\s*$",part,re.M),
        }
    return out


def audit_host():
    cc=os.environ.get("CC","gcc")
    assert sha(PARENT.read_bytes())==PIN and sha(HEADER.read_bytes())==HEADER_SHA
    sources={"base":PARENT,"prune":HERE/"prune.c","cfg":HERE/"entry.c"}
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero"]
    result={"scope":"Windows x86-64 GCC from actual C, not target-side register allocation",
            "compiler":subprocess.check_output([cc,"--version"],text=True).splitlines()[0],
            "flags":flags,"selectors":{},
            "source_sha256":{k:sha(p.read_bytes()) for k,p in sources.items()}}
    with tempfile.TemporaryDirectory(dir=HERE,prefix="layout-work-") as work:
        td=Path(work)
        env=os.environ|{n:work for n in ("TMP","TEMP","TMPDIR")}
        for sel in (0,1):
            details={}
            for label,path in sources.items():
                out=td/(label+".s")
                tree=td/(label+".gimple")
                subprocess.run([cc,*flags,f"-DEIK_SEL={sel}","-include",str(HEADER),
                                f"-fdump-tree-optimized={tree}","-S",str(path),"-o",str(out)],
                               cwd=HERE,env=env,check=True,timeout=30)
                asm=parse_x64(out.read_text(encoding="ascii"))
                ir=parse_tree(tree.read_text(encoding="ascii"))
                assert all("eik_"+n in asm and "eik_"+n in ir for n in ("sigmoid","tanh","exp")), (asm.keys(),ir.keys())
                details[label]={"gimple":ir,"machine":asm}
            result["selectors"][str(sel)]=details
    return result


def main():
    report={"machine_host":audit_host(),"abi_probe":emit_abi()}
    text=json.dumps(report,indent=2)+"\n"
    (HERE/"layout.json").write_bytes(text.encode("ascii"))
    for sel,data in report["machine_host"]["selectors"].items():
        for stage,d in data.items():
            row={k:(v["basic_blocks"],v["phis"]) for k,v in d["gimple"].items() if "eik_" in k}
            print(sel,stage,row)


if __name__=="__main__":
    main()
