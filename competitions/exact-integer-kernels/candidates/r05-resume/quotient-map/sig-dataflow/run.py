"""Compile typed-index broad sigmoid probes, native census and target ISA trace.

python -B run.py
python -B run.py --keep-build
"""

import argparse
import ctypes as ct
from collections import defaultdict
import gzip
from hashlib import sha256
import inspect
import json
import math
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

import numpy as np

from dataflow import LOW, MID, NEG_EP_END, NEG_END, POS_END, SHAPES, emit
from envelope import ARCH, GRID, W, domain, weight

DEST=Path(__file__).resolve().parent
sys.path.insert(0,str(DEST.parent))
from exp_leaf import c_oracle
from quotient import DLL, HEADER, HEADER_SHA, PARENT, PARENT_SHA, PTR, TEMPLATE, TEMPLATE_SHA, gcc, ptr, sha

SIGN=0x80000000
BANKS={
    "pos_q2":(LOW,MID), "neg_q2":(SIGN+LOW,SIGN+MID),
    "pos_ep":(MID,POS_END), "neg_ep":(SIGN+MID,SIGN+NEG_EP_END),
    "neg_cb":(SIGN+NEG_EP_END,SIGN+NEG_END)
}


def thumb_extra():
    from trace import thumb
    code=inspect.getsource(thumb)
    marker="        elif h & 0xff00 == 0xb000:\n"
    assert code.count(marker)==1
    add="""        elif h & 0xff00 == 0xb200:
            op = h >> 6 & 3
            bits = 8 if op & 1 else 16
            w = r[rs] & ((1 << bits)-1)
            r[rd] = (signed(w,bits) & MASK) if op<2 else w
        elif h & 0xf800 == 0xc800:
            # Thumb1 LDMIA. No writeback if base in register list.
            base = h >> 8 & 7
            addr = r[base]
            inds = [i for i in range(8) if (h >> i) & 1]
            assert inds
            for i,dst in enumerate(inds):
                r[dst] = mem.read(addr+4*i,4)
            if base not in inds:
                r[base] = addr+4*len(inds)
"""
    ns=dict(thumb.__globals__)
    exec(compile(code.replace(marker,add+marker),"<sig-dataflow Thumb extensions>","exec"),ns)
    fn=ns["thumb"]
    # UXTH r0,r0; BX lr; also LDM r0!, {r1,r2}, then move r1 into result.
    assert fn(0x1000,{0x1000:bytes.fromhex("80b27047")},0xabcdef68)==(0xef68,2)
    assert fn(0x1000,{0x1000:bytes.fromhex("06c808467047"),0x2000:bytes.fromhex("7856341201000000")},0x2000)==(0x12345678,3)
    return fn


def audit_model(rows,cuts,proofs):
    """Full-bank exact integer audit of cuts, positive quotient lift and packing."""
    f=np.arange(65536,dtype=np.int64)
    S=1<<31
    M=(1<<32)-1
    sign=lambda z:((z+S)&M)-S
    ans={"q2_words":0,"ep_positive_words":0,"ep_negative_words":0,"deep_words":0,
         "max_abs_old_deep_b_times_centered_low":0,
         "max_abs_observed_q2_delta_y":[0,0,0]}
    for i,(q,v,c) in enumerate(rows["qr"]):
        words=LOW+(i<<16)+f
        a=sign(q-c*f)>>15
        y=v+(q&255)*f+(sign(a*f)>>15)
        y&=M
        assert np.array_equal(y>=S,words<cuts[0])
        mask=words>=cuts[0]
        assert np.array_equal((((y[mask]<<1)+129)&M)>=S,words[mask]>=cuts[1])
        qnew=proofs[i]["signed_q_prime"]
        z=v+(q&255)*f+(sign((sign(qnew-c*f)>>15)*f)>>15)
        d=np.abs(sign(z-y))
        biggest=int(d.max())
        assert biggest<=proofs[i]["err_y"]
        g=i>>7
        ans["max_abs_observed_q2_delta_y"][g]=max(ans["max_abs_observed_q2_delta_y"][g],biggest)
        ans["q2_words"]+=len(f)
    for i,(q,v,p) in enumerate(rows["er"]):
        words=MID+(i<<16)+f
        slope=((p-(q&255)*f)&M)>>15
        a=((q-slope*f)&M)>>15
        y=(v+(p&65535)*f+(((a*f)&M)>>15))&M
        assert int(y.min())>=768
        assert np.array_equal((y-768)>>10,((y>>2)-192)>>8)
        active=words<NEG_EP_END
        assert np.array_equal((((y[active]<<1)-135)&M)>=S,words[active]>=cuts[2])
        ans["ep_positive_words"]+=len(f)
        ans["ep_negative_words"]+=int(active.sum())
    fc=f-32768
    for p,v,q in rows["dr"]:
        b=((q-(q&255)*fc)&M)>>14
        big=int(np.abs(b*fc).max())
        assert big<S
        ans["max_abs_old_deep_b_times_centered_low"]=max(ans["max_abs_old_deep_b_times_centered_low"],big)
        ans["deep_words"]+=len(f)
    return ans


def corpus():
    assert sha(GRID)==json.loads(GRID.with_suffix("").with_suffix(".json").read_bytes())["raw_sha256"]
    out={a:[] for a in ARCH}
    with gzip.open(GRID,"rt",encoding="ascii") as z:
        for line in z:
            a,fn,x,y,c=json.loads(line)
            if fn=="sigmoid":
                out[a].append((int(x,16),int(y,16),c["50"]))
    assert [x[0] for x in out[ARCH[0]]]==[x[0] for x in out[ARCH[1]]]
    return out


def exact_inputs(grid,cuts):
    def cap(w):
        return domain(w,"all_central_table_banks")
    edges=set(x for a,b in BANKS.values() for x in (a,b-1))
    edges.update(t+delta+s for t in cuts for delta in range(-32,33) for s in (0,SIGN) if cap(t+delta+s))
    for low,high in BANKS.values():
        for w in range(low,high,65536):
            for off in (0,1,32767,32768,65534,65535):
                edges.add(w+off)
    return sorted(edges|{w for w,_,_ in grid if cap(w)})


def host(build,cor,checks,quick,ubsan=False):
    driver=build/"batch.c"
    names=[f"sig_fast_{t}" for t in SHAPES]
    driver.write_text("\n".join(f"uint32_t {n}(uint32_t);" for n in names)+
        "\nvoid bulk(uint32_t s,uint32_t w,uint32_t n,uint32_t *o){\n"
        " uint32_t (*const f[])(uint32_t)={"+",".join(names)+"};\n"
        " for(uint32_t i=0;i<n;++i) o[i]=f[s](w+i);\n}\n",encoding="ascii")
    lib=build/("probe"+DLL)
    flags=["-fsanitize=undefined","-fsanitize-undefined-trap-on-error"] if ubsan else []
    gcc(build,"-ffreestanding","-fno-builtin","-ftrapv","-include","stdint.h",
        *flags,*(build/f"{m}.c" for m in SHAPES),driver,"-o",lib)
    proc=ct.CDLL(str(lib))
    bulk=proc.bulk
    bulk.argtypes,bulk.restype=[ct.c_uint32,ct.c_uint32,ct.c_uint32,PTR],None
    ref=c_oracle(build,PARENT,"sig_df_ref")
    exact=c_oracle(build,TEMPLATE,"sig_df_exact",exact=True)
    audited=0
    host_grid={}
    a,b=ct.c_uint32(),ct.c_uint32()
    for w in checks+sorted({x for x,_,_ in cor if not domain(x,"all_central_table_banks")}):
        ref(0,w,1,ct.byref(a)); exact(0,w,1,ct.byref(b))
        assert a.value==b.value,(f"{w:08x}",a.value,b.value)
        audited+=1
        status={}
        for i,name in enumerate(SHAPES):
            bulk(i,w,1,ct.byref(b))
            y=b.value
            assert (y>0)==domain(w,"all_central_table_banks")
            assert y<=1 or y==a.value
            status[name]=y
        host_grid[w]=status
    for w,y,_ in cor:
        for x in host_grid[w].values():
            assert x<=1 or x==y,(f"{w:08x}",x,y)
    banks={}
    if not quick:
        refbuf=np.empty(65536,np.uint32)
        buf=[np.empty(65536,np.uint32) for _ in SHAPES]
        for region,(a,b) in BANKS.items():
            out={k:{"accepted":0,"cold":0,"wrong_accept":0} for k in SHAPES}
            sums={k:sha256() for k in (*SHAPES,"reference")}
            for low in range(a,b,65536):
                ref(0,low,65536,ptr(refbuf))
                sums["reference"].update(refbuf.astype("<u4").tobytes())
                for i,shape in enumerate(SHAPES):
                    buf_i=buf[i]
                    bulk(i,low,65536,ptr(buf_i))
                    good=buf_i>1
                    assert np.all(good | (buf_i==1))
                    assert np.array_equal(buf_i[good],refbuf[good]),(region,hex(low),shape)
                    out[shape]["accepted"]+=int(good.sum())
                    out[shape]["cold"]+=int((buf_i==1).sum())
                    sums[shape].update(buf_i.astype("<u4").tobytes())
                    if i==1:
                        assert np.array_equal(buf_i,buf[0]),(region,low,"exact CF")
                    if i==2:
                        assert np.array_equal(buf_i[good],buf[0][good]),(region,low,"subset")
            banks[region]={"words":b-a,"variants":out,
                           "hashes_le":{n:h.hexdigest() for n,h in sums.items()}}
            print(region,b-a,[(k,v["accepted"],v["cold"]) for k,v in out.items()],file=sys.stderr,flush=True)
    return host_grid,{"audited_exact_c_development_and_boundaries":audited,"banks":banks,
                      "candidate_ubsan_trap":ubsan,
                      "parent_for_native":"#50 EIK_SEL=1 (reference only); no old fallback linked into probes"}


def per_scope(w):
    return next((k for k,(a,b) in BANKS.items() if a<=w<b),"outside")


def target(build,cor,host_grid,dev_proof):
    from trace import aggregate,image,llvm,rv32
    thumb=thumb_extra()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    archs=(("rv32im","riscv32-unknown-elf","generic-rv32","+m,-c",rv32),
           ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",thumb))
    patch=bytearray()
    result={"llvm":llvm.llvm_version_info,"toolchain":"LLVM local ELF instruction-word tracing, not pinned frontend/QEMU",
            "native_sources":"C and companion IR generated from same typed CFG and rows",
            "compiler_counts_include_all_dispatch_and_cold_status_return":True,"rows":{},
            "shape_bonuses_no_overhead_proxy":{}}
    used={a:{t:{} for t in SHAPES} for a in ARCH}
    for arch,triple,cpu,feat,interpret in archs:
        result["rows"][arch]={}
        grid=cor[arch]
        regular=set(w for w,_,_ in grid)
        extra=sorted(set(dev_proof)-regular)
        for shape in SHAPES:
            ir=(build/f"{shape}.ll").read_text(encoding="ascii")
            m=llvm.parse_assembly(ir)
            tm=llvm.Target.from_triple(triple).create_target_machine(cpu=cpu,features=feat,opt=2,reloc="static",codemodel="small")
            m.triple,m.data_layout=triple,str(tm.target_data)
            m.verify()
            pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
            pb.getModulePassManager().run(m,pb)
            asm,obj=tm.emit_assembly(m),tm.emit_object(m)
            (build/f"{arch}-{shape}.s").write_text(asm,encoding="ascii")
            (build/f"{arch}-{shape}.o").write_bytes(obj)
            ent,maps,sz,rel=image(obj,"sig_fast_"+shape)
            trace=[]
            calls=defaultdict(list)
            for i,w in enumerate([w for w,_,_ in grid]+extra):
                y,n=interpret(ent,maps,w)
                assert y==host_grid[w][shape],(arch,shape,f"{w:08x}",f"{y:08x}",host_grid[w][shape])
                rec=(w,y,n)
                trace.append(rec)
                if i<len(grid):
                    used[arch][shape][w]=(y,n)
                    calls[per_scope(w)].append(rec)
            raw=b"".join(struct.pack("<III",*r) for r in trace)
            src={"elf_sha256":sha(obj),"asm_sha256":sha(asm.encode("ascii")),
                 "sections":sz,"code_table_bytes":sum(sz.values()),"text_relocs":rel,
                 "trace_len":len(raw),"trace_offset":len(patch),"trace_sha256":sha(raw),
                 "grid_calls":len(grid),"independent_directed_calls":len(extra),
                 "target_disagree":0,"banks":{}}
            for group,cnt in calls.items():
                a=[t for t in cnt if t[1]>1]; s=[t for t in cnt if t[1]==1]
                src["banks"][group]={"all":aggregate(cnt),"hot":aggregate(a) if a else None,
                         "cold":aggregate(s) if s else None}
            patch.extend(raw)
            result["rows"][arch][shape]=src
            print(arch,shape,{k:(v["hot"]["mean"] if v["hot"] else None) for k,v in src["banks"].items()},
                  file=sys.stderr,flush=True)

    def ratio(fn,targets):
        r=0.
        for a in targets:
            old,new=[0.]*3,[0.]*3
            for w,y,b in cor[a]:
                c=fn(a,w,b)
                for j,p in enumerate(weight(w)):
                    old[j]+=b*p
                    new[j]+=c*p
            r+=sum(p*math.log(n/o) for p,o,n in zip(W,old,new))
        return math.exp(r/6)

    def choose(a,w,b,modes):
        return min([b]+[n for t in modes for y,n in (used[a][t][w],) if y>1])

    result["shape_bonuses_no_overhead_proxy"]={
        t:{"M0_only":ratio(lambda a,w,b:choose(a,w,b,(t,)),("thumbv6m",)),
           "both_arch":ratio(lambda a,w,b:choose(a,w,b,(t,)),ARCH)}
         for t in SHAPES}
    result["shape_bonuses_no_overhead_proxy"]["free_per_word_all_shapes"]=ratio(
        lambda a,w,b:choose(a,w,b,SHAPES),ARCH)
    result["shape_bonuses_no_overhead_proxy"]["meaning"]="unscored pinned historical #50 grid vs local LLVM guest: min on correct hot, all repeats/dispatch/size/Hard unchanged or free; not an official paired comparison"
    z=gzip.compress(patch,mtime=0)
    (DEST/"trace.bin.gz").write_bytes(z)
    result["archive"]={"file":"trace.bin.gz","binary":"<III in,result,inst>; base 6728 grid words then sorted independent boundary words",
                       "gzip_sha256":sha(z),"raw_sha256":sha(patch)}
    return result


def worker(args,build):
    assert sha(PARENT)==PARENT_SHA and sha(HEADER)==HEADER_SHA and sha(TEMPLATE)==TEMPLATE_SHA
    rows,cuts,proof=emit(PARENT.read_text(),build)
    model=audit_model(rows,cuts,proof)
    cor=corpus()
    directed=exact_inputs(cor[ARCH[0]],cuts)
    grid,obs=host(build,cor[ARCH[0]],directed,args.quick,args.ubsan)
    report={"public_50_sha256":PARENT_SHA,"true_sat":None,"no_score_inputs":True,
         "design_scope":"typed-index hot branches only, 0=out-of-domain, 1=pinned parent would need or receive ambiguity",
         "total_bank_words":sum(b-a for a,b in BANKS.values()),"lift_cuts":[f"0x{x:08x}" for x in cuts],
         "model_audit":model,"native":obs,"quantized_rows":proof,
         "grid_receipt_sha256":sha(GRID),"local_GCC":sp.check_output(
              [os.environ.get("CC","gcc"),"--version"],text=True).splitlines()[0]}
    if not args.native_only:
        report["target"]=target(build,cor,grid,directed)
    for s in SHAPES:
        raw=(build/f"{s}.c").read_bytes()
        if not args.ubsan:
            (DEST/f"sig-fast-{s}.c").write_bytes(raw)
        report[f"c_sha256_{s}"]=sha(raw)
    out="ubsan-receipt.json" if args.ubsan else ("native-receipt.json" if args.native_only else "receipt.json")
    (DEST/out).write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--quick",action="store_true",help="skip exhaustive host oracle sweep; retain model and grid")
    p.add_argument("--native-only",action="store_true")
    p.add_argument("--ubsan",action="store_true",help="instrument new C only; writes independent native receipt")
    p.add_argument("--keep-build",action="store_true")
    p.add_argument("--worker",type=Path,help=argparse.SUPPRESS)
    a=p.parse_args()
    if a.ubsan and not a.native_only:
        p.error("--ubsan requires --native-only")
    if a.worker is not None:
        assert a.worker.resolve().parent==DEST
        worker(a,a.worker)
    elif a.keep_build:
        d=DEST/"build"
        d.mkdir()
        sp.run([sys.executable,"-B",__file__,*sys.argv[1:],"--worker",str(d)],check=True)
    else:
        with TemporaryDirectory(dir=DEST,prefix="sig-dataflow-") as d:
            sp.run([sys.executable,"-B",__file__,*sys.argv[1:],"--worker",d],check=True)
