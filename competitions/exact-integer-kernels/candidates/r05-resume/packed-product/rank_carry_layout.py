"""Build companion LLVM ELF and replay it against native C on a natural grid."""
import argparse
import gzip
import hashlib
import importlib.util
import inspect
import json
import os
import re
import struct
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

import llvmlite.binding as llvm

from rank_carry import HEADER_SHA, HERE, HI, LO, RT, expression, sha

TRACE = HERE.parent / "quotient-map/trace.py"
TRACE_SHA = "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
NATIVE = """
#include <stdint.h>
#include <stdio.h>
uint32_t eik_tanh(uint32_t);
int main(void)
{
    uint32_t w;
    while (scanf("%x",&w)==1)
        printf("%08x\\n",eik_tanh(w));
    return 0;
}
"""


def load_trace():
    assert sha(TRACE)==TRACE_SHA
    spec=importlib.util.spec_from_file_location("eik_replay", TRACE)
    tr=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tr)
    # Local ISA additions for this object. No change to the sibling file.
    text=inspect.getsource(tr.thumb)
    mark="        elif h & 0xff00 == 0xb000:"
    assert text.count(mark)==1
    text=text.replace(mark, """        elif h & 0xff00 == 0xb200:  # SXTH/SXTB/UXTH/UXTB
            k = h >> 6 & 3
            bits = 8 if k & 1 else 16
            a = r[rs] & ((1 << bits) - 1)
            r[rd] = signed(a, bits) & MASK if k < 2 else a
        elif h & 0xf000 == 0xc000:  # no PC in STMIA/LDMIA T1
            rb, mask = h >> 8 & 7, h & 255
            load = bool(h & 0x0800)
            addr = r[rb]
            for rr in range(8):
                if mask >> rr & 1:
                    if load:
                        r[rr] = mem.read(addr, 4)
                    else:
                        mem.write(addr, 4, r[rr])
                    addr += 4
            if not load or not (mask >> rb & 1):
                r[rb] = addr
""" + mark)
    exec(text, vars(tr))
    return tr


def parse(src, rep):
    s=src.read_text(encoding="ascii")
    tmpl=(HERE/"rank-carry.in.c").read_text(encoding="ascii")
    b=rep["coarse_index_shift"]
    logic=expression(tmpl.split("@TABLES@")[1],b,rep["output_first"],rep["compare_dispatch"])
    assert logic.split("uint32_t eik_tanh(",1)[1] == s.split("uint32_t eik_tanh(",1)[1]

    def flat(key):
        chunk=re.search(rf"{key}\[(\d+)\] = \{{([^}}]*)\}};",s)
        tab=[int(x,16) for x in re.findall(r"0x([0-9a-f]+)u",chunk[2])]
        assert len(tab)==int(chunk[1])
        return tab
    dispatch,digits=flat("rc_dispatch"),flat("rc_digits")
    rows=[(int(x,16),int(y,16)) for x,y in re.findall(r"\{0x([0-9a-f]+)u,0x([0-9a-f]+)u\}",s)]
    assert len(rows)==rep["rows"]+1
    return dispatch,digits,rows


def companion(b, yd, dispatch, digits, rows, compare_dispatch):
    d,n,r=len(dispatch),len(digits),len(rows)
    from32=lambda seq: ", ".join(f"i32 {v}" for v in seq)
    constrow=", ".join(f"[2 x i32] [i32 {a},i32 {c}]" for a,c in rows)
    select=f"""\
  %gn = lshr i32 %de, {b}
  %cut = and i32 %de, {(1<<b)-1}
  %off = and i32 %u, {(1<<b)-1}
  %cmp = icmp uge i32 %off, %cut
  %one = zext i1 %cmp to i32
  %g = add i32 %gn, %one
""" if compare_dispatch else f"""\
  %carryrow = add i32 %u, %de
  %g = lshr i32 %carryrow, {b}
"""
    return f"""@disp = internal unnamed_addr constant [{d} x i32] [{from32(dispatch)}], align 4
@dig = internal unnamed_addr constant [{n} x i32] [{from32(digits)}], align 4
@rows = internal unnamed_addr constant [{r} x [2 x i32]] [{constrow}], align 4

define dso_local i32 @eik_tanh(i32 %w) nounwind {{
entry:
  %a = and i32 %w, 2147483647
  %u = sub i32 %a, {LO}
  %ok = icmp ult i32 %u, {HI-LO}
  br i1 %ok, label %lookup, label %miss
lookup:
  %coarse = lshr i32 %u, {b}
  %dp = getelementptr inbounds [{d} x i32], ptr @disp, i32 0, i32 %coarse
  %de = load i32, ptr %dp, align 4
{select}  %cp = getelementptr inbounds [{r} x [2 x i32]], ptr @rows, i32 0, i32 %g, i32 0
  %bp = getelementptr inbounds [{r} x [2 x i32]], ptr @rows, i32 0, i32 %g, i32 1
  %c = load i32, ptr %cp, align 4
  %b = load i32, ptr %bp, align 4
  %orig = and i32 %c, 8388607
  %di = sub i32 %u, %orig
  %s = and i32 %b, 65535
  %p = mul i32 %s, %di
  %k = ashr i32 %p, 20
  %st = lshr i32 %b, 16
  %i = add i32 %st, %k
  %j = add i32 %i, %g
  %jt = lshr i32 %j, 3
  %jj = getelementptr inbounds [{n} x i32], ptr @dig, i32 0, i32 %jt
  %v = load i32, ptr %jj, align 4
  %subj = and i32 %j, 7
  %sv = shl i32 %subj, 2
  %ds = lshr i32 %v, %sv
  %digit = and i32 %ds, 15
  %pp = xor i32 %p, -1
  %l = and i32 %pp, 1048575
  %ls = lshr i32 %c, 27
  %left = lshr i32 %l, %ls
  %carry0 = icmp ult i32 %left, %digit
  %carry = zext i1 %carry0 to i32
  %j2 = add i32 %i, %carry
  %y = add i32 %j2, {yd}
  %sign = and i32 %w, -2147483648
  %out = or i32 %y, %sign
  ret i32 %out
miss:
  ret i32 0
}}
"""


def native(src, words):
    cc=os.environ.get("CC","gcc")
    hdr=RT/"eik.h"
    assert sha(hdr)==HEADER_SHA
    with tempfile.TemporaryDirectory(dir=HERE,prefix="rank-layout-") as d:
        d=Path(d)
        driver=d/"grid.c"
        driver.write_bytes(NATIVE.encode("ascii"))
        exe=d/"probe.exe"
        obj=d/"probe.o"
        env=os.environ | {k:str(d) for k in ("TMP","TEMP","TMPDIR")}
        f=["-std=c11","-O2","-ftrapv"]
        subprocess.run([cc,*f,"-include",str(hdr),"-c",str(src),"-o",str(obj)],
                       check=True,timeout=30,cwd=HERE,env=env)
        subprocess.run([cc,*f,str(driver),str(obj),"-o",str(exe)],
                       check=True,timeout=30,cwd=HERE,env=env)
        ans=subprocess.check_output([str(exe)],cwd=HERE,env=env,timeout=30,
            input="".join(f"{w:08x}\n" for w in words).encode("ascii"))
    return [int(v,16) for v in ans.splitlines()]


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--compare-dispatch",action="store_true")
    args=ap.parse_args()
    src=HERE/("rank-carry-cmp.c" if args.compare_dispatch else "rank-carry.c")
    rep=json.loads(src.with_suffix(".json").read_text())
    assert rep["compare_dispatch"]==args.compare_dispatch
    assert sha(src)==rep["sha256"]
    tr=load_trace()
    dp,dd,rr=parse(src,rep)
    b=rep["coarse_index_shift"]
    step=1<<b
    pos=set()
    for j,d in enumerate(dp):
        a=LO+j*step
        cut=(d if args.compare_dispatch else -d)&(step-1)
        offsets=(0,step//2,step-1,cut-1,cut)
        pos.update(a+o for o in offsets if 0<=o and a+o<HI)
    good=sorted(pos)+[w|0x80000000 for w in sorted(pos)]
    outside=[0,1,0x80000000,LO-1,(LO-1)|0x80000000,HI,HI|0x80000000,
             0x7f800000,0xff800000,0x7f800001,0xffffffff]
    words=good+outside
    expected=native(src,words)
    assert len(words)==len(expected) and all(expected[:len(good)]) and not any(expected[len(good):])
    ir=companion(b,rep["output_first"],dp,dd,rr,args.compare_dispatch)
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    out={"source_sha256":sha(src),"llvm":list(llvm.llvm_version_info),"tracer_source_sha256":TRACE_SHA,
         "thumb_local_extensions":["extend","ldm/stm"],"scope":"LLVM companion ELF, not pinned frontend/QEMU",
         "grid":"every coarse input bucket: 0, midpoint, last, and both sides of its exact partition cut; both signs",
         "targets":{}}
    for abi,triple,cpu,fs,execute in (
        ("rv32im","riscv32-unknown-elf","generic-rv32","+m,-c",tr.rv32),
        ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",tr.thumb),
    ):
        m=llvm.parse_assembly(ir)
        tm=llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu,features=fs,opt=2,reloc="static",codemodel="small")
        m.triple=triple
        m.data_layout=str(tm.target_data)
        m.verify()
        pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(m,pb)
        a=tm.emit_assembly(m).split(".Lfunc_end0:",1)[0]
        asm=HERE/f"layout-{src.stem}-{abi}.s"
        asm.write_bytes(a.encode("ascii"))
        obj=tm.emit_object(m)
        entry,mem,sizes,reloc=tr.image(obj,entry_symbol="eik_tanh")
        assert len(re.findall(r"^\s+(muls?)\b",a,re.M))==1
        comp=[]
        for w,y in zip(words,expected):
            got,steps=execute(entry,mem,w)
            assert got==y,(abi,hex(w),hex(got),hex(y))
            comp.append((w,got,steps))
        bb=b"".join(struct.pack("<III",*t) for t in comp)
        path=HERE/f"trace-{src.stem}-{abi}.bin.gz"
        path.write_bytes(gzip.compress(bb,mtime=0))
        out["targets"][abi]={
            "layout":asm.name,"layout_sha256":sha(asm),"elf_sha256":hashlib.sha256(obj).hexdigest(),
            "sections":sizes,"code_and_tables":sum(sizes.values()),"text_relocs":reloc,
            "raw_trace":path.name,"raw_trace_sha256":hashlib.sha256(bb).hexdigest(),
            "in_range":Counter(x[2] for x in comp[:len(good)]),
            "out_of_range":Counter(x[2] for x in comp[len(good):]),"mismatches":0,
        }
    text=json.dumps(out,indent=2)+"\n"
    (HERE/f"layout-{src.stem}.json").write_bytes(text.encode("ascii"))
    print(text,end="")


if __name__=="__main__":
    main()
