"""One-product pre-round quotient/remainder; shared sigmoid and half-scale tanh.

python -B probe.py                  # native all words + both actual ISA traces
python -B probe.py --keep-build     # keep C, SSA, asm and ELF for inspection
python -B probe.py --native-only    # no target traces (separate receipt name)

C11 numbers are all uint32_t. Decimal/Fraction are confined to generation.
No reciprocal/range reduction, Padé or already-rounded input coordinate.
"""

import argparse
import ctypes as ct
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from fractions import Fraction as F
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

import numpy as np

DEST = Path(__file__).resolve().parent
sys.path.insert(0, str(DEST.parent))  # only import prior harnesses, never write to them
from exp_leaf import c_oracle
from quotient import DLL, HEADER, HEADER_SHA, N, PARENT, PARENT_SHA, PTR, TEMPLATE, TEMPLATE_SHA, gcc, ptr, sha
from sig_rank import thumb_extend


STEP = 8192
Q = 1 << 14
E = 8066    # equals 2^14 * (47/128 + 1/8 + 1/8192), strict aggregate bound
SIG = 0x3f000000
TAN = 0x3e800000
SIGN = 0x80000000
ALL = 0xffffffff
lanes = (("sigmoid+", 0, SIG, 0), ("sigmoid-", 1, SIG | SIGN, 0x3f800000),
         ("tanh+", 2, TAN, 0), ("tanh-", 2, TAN | SIGN, 0))
SHAPES = ("split","generic","half")


def endpoint(y):
    with localcontext(prec=70):
        p = y.copy_negate().exp()
        l, h = F(p.next_minus()), F(p.next_plus())
    return (1-h)/(1+h)*(1<<27), (1-l)/(1+l)*(1<<27)


def seam():
    # 2|x|=ln(5/3) when tanh(|x|) crosses precisely 1/4.
    with localcontext(prec=70) as c:
        c.rounding = ROUND_FLOOR
        l = Decimal(5)/3
        c.rounding = ROUND_CEILING
        h = Decimal(5)/3
        l, h = F(l.ln().next_minus()), F(h.ln().next_plus())
    a, b = ((v-F(1,2))*(1<<24)//1 for v in (l,h))
    assert a==b and 0<a+1<N
    return int(a+1)


def quant(l,h,grid):
    a,b=round(l*grid),round(h*grid)
    assert a==b
    return a


def make():
    # In x-word units |X''| < (47/256)*2^-21.
    # Half of the secant sag plus worst slope and intercept quantization.
    assert F(11985,65536) < F(47,256)
    assert (F(47,256)*(STEP**2)/((1<<21)*16) + F(STEP,4*Q) + F(1,8192))*Q == E
    with localcontext(prec=70):
        brackets=[endpoint(Decimal("0.5")+Decimal(i*STEP)/(1<<24)) for i in range(N//STEP+1)]
    rows=[]
    high=0
    a_min,a_max=1<<16,0
    for (al,ah),(bl,bh) in zip(brackets,brackets[1:]):
        a=quant((bl-ah)/STEP,(bh-al)/STEP,Q)
        c=F(47,128)-F(a*STEP,2*Q)
        b=quant((al+bl)/2+c,(ah+bh)/2+c,4096)
        h,r=divmod(b,1<<16)  # only offline: H is quotient in 16-unit chunks
        assert 0<b<1<<38 and 0<a<1<<16 and 0<=r<=0xffff
        m=STEP*a+r*4
        assert m+(8*Q)<1<<32
        a_min,a_max=min(a,a_min),max(a,a_max)
        high=max(high,m)
        rows.extend((h,(r<<16)|a))
    assert len(rows)==2048
    return rows, {"cells":len(rows)//2,"stride":STEP,"bytes":4*len(rows),
                  "slope_u16_min":a_min,"slope_u16_max":a_max,"fine_numerator_upper":high,
                  "aggregate_bound_ticks_strict":E,"frac_scale":Q}


class Block:
    """Shared unsigned SSA source for C11 and the LLVM companion."""
    cmps={"ugt":">","ult":"<","ne":"!="}
    syms={"add":"+","sub":"-","mul":"*","shl":"<<","lshr":">>","and":"&","xor":"^"}

    def __init__(self,prefix=""):
        self.prefix=prefix
        self.ops=[]

    def f(self,name,op,a,b=None):
        name=self.prefix+name
        self.ops.append((name,op,a,b))
        return name

    def reject(self,cond,value):
        self.ops.append((None,"guard",cond,value))

    def ret(self,value):
        self.ops.append((None,"ret",value,None))

    def c(self,indent="    "):
        def val(v):
            return f"{v}u" if isinstance(v,int) else v
        out=[]
        for n,op,a,b in self.ops:
            if op=="guard":
                line=f"if ({a}) return {val(b)};"
            elif op=="ret":
                line=f"return {val(a)};"
            elif op=="load":
                line=f"uint32_t {n} = anchors[{a}];"
            elif op=="zext":
                line=f"uint32_t {n} = {a};"
            else:
                line=f"uint32_t {n} = {val(a)} {self.syms.get(op,self.cmps.get(op))} {val(b)};"
            out.append(indent+line)
        return out

    def ir(self):
        def val(v):
            return str(v) if isinstance(v,int) else "%"+v
        out=[]
        j=0
        for n,op,a,b in self.ops:
            if op=="guard":
                k=self.prefix+str(j)
                out += [f"  br i1 %{a}, label %bad{k}, label %good{k}",
                        f"bad{k}:",f"  ret i32 {b}",f"good{k}:"]
                j+=1
            elif op=="ret":
                out.append(f"  ret i32 {val(a)}")
            elif op=="load":
                out += [f"  %{n}_p = getelementptr inbounds [2048 x i32], ptr @anchors, i32 0, i32 %{a}",
                        f"  %{n} = load i32, ptr %{n}_p, align 4"]
            elif op=="zext":
                out.append(f"  %{n} = zext i1 %{a} to i32")
            else:
                cmd=("icmp "+op) if op in self.cmps else op
                out.append(f"  %{n} = {cmd} i32 {val(a)}, {val(b)}")
        return out


def rounding(b, s, is_sig, choice, basis=None):
    """s=log2 of output spacing in latent X units, 1..4."""
    f=b.f
    if isinstance(s,int):
        exp,step,half,span,hlift=14+s,1<<(14+s),1<<(13+s),(1<<(14+s))-1,4-s
        lim=step-2*E
    else:
        exp=f("exp","add",14,s)
        step=f("step","shl",1,exp)
        half=f("half","lshr",step,1)
        span=f("mask","sub",step,1)
        lim=f("lim","sub",step,2*E)
        hlift=f("hlift","sub",4,s)
    f("n","add","num",half)
    f("frac","and",b.prefix+"n",span)
    f("rem","sub",b.prefix+"frac",E)
    b.reject(f("uncertain","ugt",b.prefix+"rem",lim),1)
    f("rankbase","shl","h",hlift)
    f("tail","lshr",b.prefix+"n",exp)
    rank=f("rank","add",b.prefix+"rankbase",b.prefix+"tail")
    if is_sig:
        if choice==1:
            out=f("out","sub",0x3f000000,rank)
        elif choice==0:
            out=f("out","add",0x3f000000,rank)
        else:
            f("negmask","sub",0,"sign")
            f("flip","xor",rank,b.prefix+"negmask")
            f("signed","add",b.prefix+"flip","sign")
            out=f("out","add",0x3f000000,b.prefix+"signed")
    else:
        off=(123+choice)<<23 if choice is not None else basis
        f("magnitude","add",rank,off)
        out=f("out","add",b.prefix+"magnitude","signword")
    b.ret(out)


def rounding_half(b,s,is_sig,flag):
    """Exact integer half-grid quotient; exclude the two half-cells at a midpoint."""
    f=b.f
    d=1<<s
    fused=f("carry","add","halfq",d+1)
    pm=f("phase","and",fused,2*d-1)
    b.reject(f("ambiguous","ult",pm,2),1)
    n=f("nrank","lshr",fused,s+1)
    if is_sig:
        out=f("out","sub",0x3f000000,n) if flag else f("out","add",0x3f000000,n)
    else:
        raw=f("magnitude","add",n,(123+flag)<<23)
        out=f("out","add",raw,"signword")
    b.ret(out)


def family(which,shape,cut):
    is_sig=which=="sig"
    name=f"pr_{which}_{shape}"
    pro=Block()
    f=pro.f
    f("mag","and","x",SIGN-1)
    f("u","sub","mag",SIG if is_sig else TAN)
    pro.reject(f("outside","ugt","u",N-1),0)
    f("i","lshr","u",13)
    f("row","shl","i",1)
    f("row1","add","row",1)
    f("h","load","row")
    f("packed","load","row1")
    f("lo","and","u",STEP-1)
    f("a","and","packed",0xffff)
    f("p0","lshr","packed",16)
    f("p","shl","p0",2)
    f("d","mul","a","lo")
    f("num","add","d","p")
    if shape=="half":
        f("halftail","lshr","num",13)
        f("halfq","add","h","halftail")  # H is pre-scaled by 32 in this layout
    if is_sig:
        f("sign","lshr","x",31)
        if shape!="generic":
            cond=f("isneg","ne","sign",0)
        else:
            s=f("s","sub",4,"sign")
    else:
        f("signword","and","x",SIGN)
        # Half variant can use its approximation to choose the output
        # binade: a mismatch falls strictly within 1/2 of the shared seam.
        cond=f("above","ugt","halfq",(1<<26)-1) if shape=="half" else f("above","ugt","u",cut-1)
        if shape=="generic":
            f("bank","zext",cond)
            s=f("s","add",1,"bank")
            f("offidx","add",123,"bank")
            basis=f("basis","shl","offidx",23)
    c=[f"uint32_t {name}(uint32_t x)","{"]+pro.c()
    ir=[f"define dso_local i32 @{name}(i32 %x) {{","entry:"]+pro.ir()
    if shape!="generic":
        c.append(f"    if ({cond}) {{")
        ir.append(f"  br i1 %{cond}, label %take1, label %take0")
        for flag in (1,0):
            b=Block(f"p{flag}_")
            s=4-flag if is_sig else 1+flag
            if shape=="half":
                rounding_half(b,s,is_sig,flag)
            else:
                rounding(b,s,is_sig,flag)
            c.extend(b.c("        "))
            if flag==1:
                c.append("    } else {")
            ir.extend([f"take{flag}:"]+b.ir())
        c.append("    }")
    else:
        b=Block("p_")
        rounding(b,s,is_sig,None,None if is_sig else basis)
        c.extend(b.c())
        ir.extend(b.ir())
    return name,"\n".join(c+["}",""]),"\n".join(ir+["}",""])


def sources(build, rows, cut):
    for shape in SHAPES:
        vals=[(v<<5) if shape=="half" and i%2==0 else v for i,v in enumerate(rows)]
        assert all(0<=v<1<<32 for v in vals)
        tab=("/* Integer shared pre-round probe. 0 = outside; 1 = unresolved; no fallback. */\n"
             "static const uint32_t anchors[2048] = {\n"+
             "".join("    "+", ".join(f"0x{v:08x}u" for v in vals[i:i+8])+",\n" for i in range(0,len(vals),8))+
             "};\n\n")
        ti="@anchors = internal unnamed_addr constant [2048 x i32] ["+", ".join(f"i32 {v}" for v in vals)+"], align 4\n"
        funcs=[family(which,shape,cut) for which in ("sig","tanh")]
        (build/f"{shape}.c").write_text(tab+"\n".join(c for _,c,_ in funcs),encoding="ascii",newline="\n")
        (build/f"{shape}.ll").write_text(ti+"\n".join(ir for _,_,ir in funcs),encoding="ascii",newline="\n")


def host(build,cut):
    dll=build/("pre_round"+DLL)
    names=[f"pr_{f}_{s}" for s in SHAPES for f in ("sig","tanh")]
    drv=build/"call.c"
    drv.write_text("\n".join(f"uint32_t {p}(uint32_t);" for p in names)
        +"\nvoid bulk(uint32_t j,uint32_t w,uint32_t n,uint32_t *out){\n"
        "  uint32_t (*const f[])(uint32_t)={"+",".join(names)+"};\n"
        "  for(uint32_t i=0;i<n;++i)out[i]=f[j](w+i);\n}\n",encoding="ascii")
    gcc(build,"-ffreestanding","-fno-builtin","-ftrapv","-include","stdint.h",
        *(build/f"{s}.c" for s in SHAPES),drv,"-o",dll)
    lib=ct.CDLL(str(dll))
    bulk=lib.bulk
    bulk.argtypes,bulk.restype=[ct.c_uint32,ct.c_uint32,ct.c_uint32,PTR],None
    assert sha(PARENT)==PARENT_SHA and sha(TEMPLATE)==TEMPLATE_SHA and sha(HEADER)==HEADER_SHA
    ref=c_oracle(build,PARENT,"pre_ref")
    exact=c_oracle(build,TEMPLATE,"pre_exact",exact=True)
    result={}
    out,truth,backup,short=(np.empty(N,np.uint32) for _ in range(4))
    keep={}
    audit=0
    dtype=ct.c_uint32
    for j,(key,fn,base,reverse) in enumerate(lanes):
        pick=j//2
        ref(fn,base,N,ptr(truth))
        if reverse:
            np.subtract(np.uint32(reverse),truth,out=truth)
        bulk(pick,base,N,ptr(out))
        bulk(pick+2,base,N,ptr(backup))
        assert np.array_equal(out,backup)
        bulk(pick+4,base,N,ptr(short))
        good=out>1
        fine=short>1
        assert np.all(good|(out==1)) and not np.any(good&(out!=truth)),key
        assert np.all(fine|(short==1)) and not np.any(fine&(short!=truth)),key
        edges=set(range(cut-64,cut+65))
        edges.update((N-1)*i//4096 for i in range(4097))
        # Directed examples for both midpoint and boundary costs.
        for mask in (good,out==1):
            edges.add(int(np.flatnonzero(mask)[0]))
        if j>=2:
            for mask in (good,out==1):
                for off in (0,cut):
                    end=cut if not off else N
                    q=np.flatnonzero(mask[off:end])
                    if len(q): edges.add(off+int(q[0]))
        val=dtype()
        for i in edges:
            exact(fn,base+i,1,ct.byref(val))
            y=reverse-val.value if reverse else val.value
            assert y==int(truth[i]),(key,i,y,truth[i])
        audit+=len(edges)
        misses=[0,SIGN,base-1,base+N,0x7f800000,0xff800000,ALL]
        for w in misses:
            for k in (pick,pick+2,pick+4):
                bulk(k,w,1,ct.byref(val))
                assert val.value==0
        result[key]={"confirmed":int(good.sum()),"unresolved":int((out==1).sum()),"wrong_accepted":0,
            "shape_outputs_match_all":True,"hash_ref_le":sha(truth.astype("<u4").tobytes()),
            "hash_out_le":sha(out.astype("<u4").tobytes()),
            "exact_c_checked":len(edges),"out_of_domain_checks_three_shapes":3*len(misses),
            "half_guard":{"confirmed":int(fine.sum()),"unresolved":int((short==1).sum()),"wrong_accepted":0,
                          "hash_out_le":sha(short.astype("<u4").tobytes())}}
        if j>=2:
            result[key]["confirmed_per_output_binade_by_exact_real_seam"]={
                "-3":[int(good[:cut].sum()),cut],"-2":[int(good[cut:].sum()),N-cut]}
            result[key]["half_guard"]["confirmed_per_output_binade_by_exact_real_seam"]={
                "-3":[int(fine[:cut].sum()),cut],"-2":[int(fine[cut:].sum()),N-cut]}
        keep[key]=(out.copy(),short.copy(),edges,misses)
        print(key,result[key]["confirmed"],"confirmed,",result[key]["unresolved"],"undecided; half",
              result[key]["half_guard"]["confirmed"],"confirmed",file=sys.stderr,flush=True)
    return result,keep,audit


def targets(build,keep,cut):
    from trace import aggregate,image,llvm,rv32
    thumb=thumb_extend()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    grid=sorted({2048*k+i for k in range(4096) for i in (0,2047,(977*k+503)&2047)})
    results={"llvm":llvm.llvm_version_info,"grid_count_per_lane":len(grid),
            "compiled_source":"same unsigned op/branch blocks emit C11 and LLVM IR; local ELF ISA trace, not pinned contest frontend/QEMU",
            "shapes":{}}
    archive=bytearray()
    for shape in SHAPES:
        results["shapes"][shape]={}
        for arch,triple,cpu,feats,run in (
            ("rv32im","riscv32-unknown-elf","generic-rv32","+m,-c",rv32),
            ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",thumb)):
            tm=llvm.Target.from_triple(triple).create_target_machine(cpu=cpu, features=feats,opt=2,reloc="static",codemodel="small")
            ir=(build/f"{shape}.ll").read_text(encoding="ascii")
            m=llvm.parse_assembly(ir)
            m.triple,m.data_layout=triple,str(tm.target_data)
            m.verify()
            pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
            pb.getModulePassManager().run(m,pb)
            obj,asm=tm.emit_object(m),tm.emit_assembly(m)
            (build/f"{shape}-{arch}.o").write_bytes(obj)
            (build/f"{shape}-{arch}.s").write_text(asm,encoding="ascii")
            boards={}
            for j,(lane,_,base,_) in enumerate(lanes):
                symbol=f"pr_{'sig' if j<2 else 'tanh'}_{shape}"
                start,maps,sizes,relocs=image(obj,symbol)
                default,half,edges,misses=keep[lane]
                expect=half if shape=="half" else default
                # For trace/checkpoint data, retain directed edges only, not
                # the regular host exact-c audit grid.
                selected=sorted((edges & (set(range(cut-64,cut+65)) | {min(edges),max(edges)}))-set(grid))
                good,unk,away,main=[],[],[],[]
                all_rows=[]
                for idx,w in enumerate([base+i for i in grid+selected]+misses):
                    y,c=run(start,maps,w)
                    valid=base<=w<base+N
                    assert y==(int(expect[w-base]) if valid else 0),(shape,arch,lane,hex(w),hex(y))
                    row=(w,y,c)
                    all_rows.append(row)
                    if not valid:
                        away.append(row)
                    elif idx<len(grid):
                        main.append(row)
                        (good if y>1 else unk).append(row)
                raw=b"".join(struct.pack("<III",*x) for x in all_rows)
                boards[lane]={"domain_grid":aggregate(main),"accepted":aggregate(good),"unresolved":aggregate(unk),
                    "outside":aggregate(away),"target_differences":0,"directed_edges":len(selected),
                    "raw_offset":len(archive),"raw_size":len(raw),"raw_sha256":sha(raw)}
                archive.extend(raw)
                print(shape,arch,lane,"hit",aggregate(good)["mean"],"miss",aggregate(unk)["mean"],file=sys.stderr,flush=True)
            results["shapes"][shape][arch]={"elf_sha256":sha(obj),"asm_sha256":sha(asm.encode("ascii")),
              "readonly_code_table_sections":sizes,"code_table_both_entries":sum(sizes.values()),
              "lanes":boards,"text_relocations":relocs}
    gz=gzip.compress(archive,mtime=0)
    (DEST/"trace.bin.gz").write_bytes(gz)
    results["archive"]={"file":"trace.bin.gz","format":"<III input, result/status, retired>",
                          "gz_sha256":sha(gz),"raw_sha256":sha(archive)}
    return results


def worker(args,build):
    rows,fmt=make()
    cut=seam()
    sources(build,rows,cut)
    report={"common_magnitude":"sigma axis [.5,1), tanh axis [.25,.5), both signs",
            "words_per_lane":N,"true_tanh_output_1_over_4_cut_offset":cut,
            "reference_sha256":PARENT_SHA,"exact_c_source_sha256":TEMPLATE_SHA,
            "seed":None,"no_score":True,"format":fmt,"rows_sha256_le":sha(struct.pack(f"<{len(rows)}I",*rows))}
    observed,keep,audit=host(build,cut)
    report["native"]=observed
    report["independent_exact_c_points"]=audit
    report["gcc"]=sp.check_output([os.environ.get("CC","gcc"),"--version"],text=True).splitlines()[0]
    if not args.native_only:
        report["targets"]=targets(build,keep,cut)
    for mode in SHAPES:
        body=(build/f"{mode}.c").read_bytes()
        (DEST/f"pre-round-{mode}.c").write_bytes(body)
        report[f"{mode}_c_sha256"]=sha(body)
    file="native-receipt.json" if args.native_only else "receipt.json"
    (DEST/file).write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--native-only",action="store_true")
    p.add_argument("--keep-build",action="store_true")
    p.add_argument("--worker",type=Path,help=argparse.SUPPRESS)
    args=p.parse_args()
    if args.worker:
        assert args.worker.resolve().parent==DEST
        worker(args,args.worker)
    elif args.keep_build:
        build=DEST/"build"
        build.mkdir()
        sp.run([sys.executable,"-B",__file__,*sys.argv[1:],"--worker",str(build)],check=True)
    else:
        with TemporaryDirectory(prefix="pre-round-",dir=DEST) as build:
            sp.run([sys.executable,"-B",__file__,*sys.argv[1:],"--worker",build],check=True)
