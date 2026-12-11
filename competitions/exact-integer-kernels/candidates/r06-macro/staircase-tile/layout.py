"""Materialize the frozen solutions; count raw-entry actual target instructions."""
from collections import Counter
from contextlib import ExitStack
import ctypes as ct
from fractions import Fraction as F
import gzip
import json
import math
import os
from pathlib import Path
import platform
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
import types

from common import HERE, t, SHA, hx
from search import carried

SIGN=1<<31
MASK=(1<<32)-1
N=8192
BEGIN=0x3f150000


class Builder:
    ops={"add":"+","sub":"-","mul":"*","lshr":">>","shl":"<<","xor":"^",
         "and":"&","or":"|","uge":">=","ult":"<","eq":"=="}
    def __init__(self,name):
        self.name=name
        self.code=[]
    def f(self,n,op,a,b=None):
        self.code.append((n,op,a,b))
        return n
    def texts(self):
        def cf(x):return f"{x&MASK}u" if isinstance(x,int) else x
        def ir(x):return str(x&MASK) if isinstance(x,int) else "%"+x
        c=[f"uint32_t {self.name}(uint32_t w) {{"]
        q=[f"define dso_local i32 @{self.name}(i32 %w) {{", "entry:"]
        ic={"eq","ult","uge"}
        for n,op,a,b in self.code:
            if op=="guard":
                c.append(f"    if ({a}) return 0u;")
                q.extend((f"  br i1 {ir(a)}, label %outside, label %{a}_ok",f"{a}_ok:"))
            elif op=="asr":
                c.append(f"    uint32_t {n}=(({cf(a)}^2147483648u)>>{cf(b)})-(2147483648u>>{cf(b)});")
                q.append(f"  %{n}=ashr i32 {ir(a)}, {ir(b)}")
            elif op=="load":
                c.append(f"    uint32_t {n}=bank[{cf(a)}][{b}];")
                q.append(f"  %{n}_ptr = getelementptr inbounds [6 x [5 x i32]], ptr @bank, i32 0, i32 {ir(a)}, i32 {b}")
                q.append(f"  %{n}=load i32, ptr %{n}_ptr, align 4")
            elif op=="bit":
                c.append(f"    uint32_t {n}={a};")
                q.append(f"  %{n}=zext i1 %{a} to i32")
            elif op=="ret":
                c.append(f"    return {a};")
                q.append(f"  ret i32 %{a}")
            else:
                c.append(f"    uint32_t {n}={cf(a)} {self.ops[op]} {cf(b)};")
                en="icmp "+op if op in ic else op
                q.append(f"  %{n}={en} i32 {ir(a)}, {ir(b)}")
        return "\n".join(c+["}",""]),"\n".join(q+["outside:","  ret i32 0","}",""])


def emit_nested(case, is_tanh, bank):
    name=("bank_" if bank else "flat_")+("tanh" if is_tanh else "sigmoid")
    k=Builder(name);f=k.f
    if is_tanh:
        f("m","and","w",SIGN-1)
    c=case["nested"]["coef"]
    assert case["outer_k"]==21 and case["n"]==N
    x="m" if is_tanh else "w"
    if bank:
        f("d","sub",x,BEGIN)
        f("region","lshr","d",23)
        f("wrong_region","uge","region",3)
        f(None,"guard","wrong_region")
        f("u","and","d",(1<<23)-1)
        f("idx","add","region",3 if is_tanh else 0)
    else:
        f("u","sub",x,int(case["raw_magnitude_base"],16))
    f("too_far","uge","u",N)
    f(None,"guard","too_far")
    if bank:
        tag=f("tag","load","idx",1)
        absent=f("absent","eq",tag,0)
        f(None,"guard",absent)
        a=f("A","and",tag,(1<<19)-1)
        b=f("base","load","idx",0)
        C=f("C","load","idx",2)
        D=f("D","load","idx",3)
        p=f("p","load","idx",4)
        s=f("s","lshr",tag,19)
    else:
        a,b,C,D,p,s=c["A"],int(case["word0"],16),c["C"],c["D"],c["p"],c["s"]
    z=f("inner0","mul",C,"u")
    z=f("inner","add",z,D)
    z=f("stair","asr",z,s)
    z=f("slope","add",a,z)
    z=f("prod","mul","u",z)
    z=f("phase","add",z,p)
    z=f("R","lshr",z,21)
    y=f("return0","add",b,z)
    if is_tanh:
        sg=f("sign","and","w",SIGN)
        y=f("return_sign","or",y,sg)
    f(None,"ret",y)
    return k.texts()


def integrated_params(case):
    d=case["integrated"]
    a,b,c=[F(v) for v in d["affine_coeff"]]
    n=case["n"]; co=math.floor(b)
    Q=1<<32
    assert co==3 and a>0 and a<F(1,2) and b>3 and c<0
    mx=carried(n-1,d["s"],d["b"])
    rad=F(d["radius"])
    assert F(1+n-1+mx,2*Q)<F(1,2)-rad
    A=round(a*Q)+(1<<31)
    B=round((b-co)*Q)
    C=round(-c*Q)
    assert 0<A<=MASK and 0<B<=MASK and 0<C<=MASK
    g_max=mx
    assert ((C>>16)*(g_max&65535)+(C&65535)*(g_max>>16)+(65535*65535>>16)) < SIGN
    assert ((C>>16)*65535+(C&65535)*(g_max>>16)+(65535*65535>>16)) < SIGN
    return {"rounded_A_with_bias":A,"slope_fraction_B":B,"opt_C_magnitude":C,
            "proven_quantized_mantissa_margin_ulp":str(F(1,2)-rad-F(1+n-1+mx,2*Q)),
            "integer_slope":co,"s":d["s"],"b":d["b"],
            "offset_p":((a+F(1,2))*(1<<case["outer_k"]))//1,
            "integer_linear":round(b*(1<<case["outer_k"])),
            "cheap_amp":d["fixed_amplitude"],"k":case["outer_k"]}


def emit_integrated(case,params,wide):
    k=Builder("integral_exact" if wide else "integral_2mul_unsafe")
    f=k.f
    f("u","sub","w",int(case["raw_magnitude_base"],16)|SIGN)
    f("too_far","uge","u",case["n"])
    f(None,"guard","too_far")
    v=f("bias_u","add","u",params["b"])
    q=f("window","lshr",v,params["s"])
    z=f("q1","add",q,1)
    z=f("subwin","shl",z,params["s"]-1)
    z=f("integrand","sub",v,z)
    g=f("G","mul",q,z)
    if wide:
        # Positive 32x12 slope term, then split 32x32 curvature. Only
        # low products, adds and their exact carries in both target images.
        B=params["slope_fraction_B"]; C=params["opt_C_magnitude"]
        b0=f("lb","mul",B&65535,"u")
        b1=f("hb","mul",B>>16,"u")
        part=f("b1_to_low","shl",b1,16)
        part=f("b1low","add",b0,part)
        f("wrapb","ult",part,b0)
        bc=f("cb","bit","wrapb")
        bhi=f("bhi0","lshr",b1,16)
        bhi=f("bhi","add",bhi,bc)
        A=params["rounded_A_with_bias"]
        low=f("witha","add",part,A)
        f("wrapa","ult",low,part)
        ah=f("ah","bit","wrapa")
        bh=f("linear_hi","add",bhi,ah)
        g0=f("gl","and",g,65535);g1=f("gh","lshr",g,16)
        a0=f("ca","mul",C&65535,g0)
        a1=f("ca1","mul",C&65535,g1)
        a2=f("ca2","mul",C>>16,g0)
        a3=f("ca3","mul",C>>16,g1)
        s=f("carry_ca","lshr",a0,16)
        s=f("camp","add",s,a1);s=f("casum","add",s,a2)
        high=f("c_inter_hi","lshr",s,16);high=f("full_c_hi","add",high,a3)
        cl0=f("ca_l0","and",a0,65535)
        cl1=f("ca_l1","shl",s,16)
        clf=f("curvature_low","or",cl0,cl1)
        f("borrow1","ult",low,clf)
        bit=f("borrow_bit","bit","borrow1")
        res=f("res_hi0","sub",bh,high);res=f("res_hi","sub",res,bit)
        k0=f("coarse","mul",params["integer_slope"],"u")
        v=f("rank","add",k0,res)
    else:
        amp=params["cheap_amp"]
        a=f("ramp","mul",params["integer_linear"],"u")
        z=f("phase","add",a,params["offset_p"])
        c=f("curvature","shl",g,abs(amp).bit_length()-1)
        num=f("num","sub" if amp<0 else "add",z,c)
        v=f("rank","lshr",num,params["k"])
    out=f("answer","sub",int(case["word0"],16),v)
    f(None,"ret",out)
    return k.texts()


def source(nested,old_case,par):
    bank=[[0]*5 for _ in range(6)]
    for i,case in enumerate(nested):
        c=case["nested"]["coef"]
        w=int(case["raw_magnitude_base"],16)
        a=(w-BEGIN)>>23
        assert 0<=a<3 and c["A"]<1<<19 and c["s"]<32
        bank[3*i+a]=[int(case["word0"],16),c["A"]|(c["s"]<<19),c["C"],c["D"],c["p"]]
    # Separate the coefficient data from the C leaf (no LTO). Keep the
    # linked, read-only data visible to the ELF loader, but opaque to IR O2
    # so the two measured bank entries really load all five fields.
    data=("#include <stdint.h>\n\nconst uint32_t bank[6][5] = {\n"+
          "\n".join("    {"+", ".join(f"{v&MASK}u" for v in y)+"}," for y in bank)+"\n};\n")
    c=["#include <stdint.h>\n\nextern const uint32_t bank[6][5];"]
    ir=["@bank = dso_local externally_initialized constant [6 x [5 x i32]] [\n"+
        ",\n".join("[5 x i32] ["+", ".join(f"i32 {v&MASK}" for v in y)+"]" for y in bank)+"\n], align 4"]
    for i,x in enumerate(nested):
        for table in (False,True):
            h,k=emit_nested(x,i==1,table)
            c.append(h);ir.append(k)
    for wide in (False,True):
        h,k=emit_integrated(old_case,par,wide)
        c.append(h);ir.append(k)
    return "\n\n".join(c),data,"\n\n".join(ir)


def compile_probe(work, src, data):
    dll=work/("probe.dll" if os.name=="nt" else "probe.so")
    sp.run([os.environ.get("CC","gcc"),"-std=c11","-O2","-ffreestanding","-fno-builtin",
            "-Wall","-Wextra","-Werror","-pedantic-errors","-fsanitize=undefined",
            "-fsanitize-undefined-trap-on-error","-shared",
            *(["-static-libgcc"] if os.name=="nt" else ["-fPIC"]),
            str(src),str(data),"-o",str(dll)],check=True,cwd=work,
           env={**os.environ,**dict.fromkeys(("TMP","TEMP","TMPDIR"),str(work))})
    return ct.CDLL(str(dll))


def isa_patch():
    m=t.load_isa()
    # Exact Thumb LDMIA extension used by some load schedules; independent
    # native comparison covers the path. Do not alter the read-only tracer.
    # The previous helper exec'd the interpreter from a source string with
    # a path, so rebuild it explicitly rather than shadow its locals.
    q=t.TRACE.read_text(encoding="utf-8")
    at="        elif h & 0xf800 == 0x4800:"
    trans="""        elif h & 0xff00 == 0xb200:
            k=h>>6&3
            b=(16,8,16,8)[k]
            u=r[rs]&((1<<b)-1)
            r[rd]=(signed(u,b)&MASK) if k<2 else u
        elif h & 0xf000 == 0xc000:
            base_reg=(h>>8)&7
            addr=r[base_reg]
            regs=[j for j in range(8) if h&(1<<j)]
            assert h&0x800 and regs
            for j,i in enumerate(regs):
                r[i]=mem.read(addr+4*j,4)
            if base_reg not in regs:
                r[base_reg]=(addr+4*len(regs))&MASK
"""
    assert q.count(at)==1
    exec(compile(q.replace(at,trans+at),str(t.TRACE),"exec"),m.__dict__)
    return m


def analytic_masses(nested):
    r={}
    for j,c in enumerate(nested):
        w=int(c["raw_magnitude_base"],16)
        a,b=float(t.xrat(w)),float(t.xrat(w+c["n"]))
        each=sum(p*(math.erf(b/(math.sqrt(2)*s))-math.erf(a/(math.sqrt(2)*s)))
                 for p,s in ((.8,3),(.2,1)))
        sign_factor=.5 if not j else 1
        r[c["lane"]]={"typical":each*sign_factor,
                       "wide":c["n"]/(1<<23)/39*sign_factor,
                       "uniform":c["n"]/(1<<23)/256*sign_factor}
    return r


def layout_budget(nested, targets):
    raw=t.HISTORY.read_bytes()
    assert SHA(raw)==t.HASH["history"]
    summary={}
    for trial in ("flat","bank"):
        bins={}
        for l in gzip.decompress(raw).splitlines():
            a,fn,w,y,cost=json.loads(l)
            if fn not in ("sigmoid","tanh"):continue
            w=int(w,16)
            old=cost["50"]
            # Gift identical measured body count to every central raw word
            # of each function, including all its physically unverified
            # signs/chart rows; let an oracle choose fastest with no dispatch.
            eligible=-5<=((w>>23)&255)-127<=2
            cap=targets[a]["paths"][f"{trial}_{fn}"]["body"]["min"]
            B,G,paid=bins.setdefault((a,fn),([0.]*3,[0.]*3,[0.]*3))
            for k,z in enumerate(t.weight(w)):
                B[k]+=z*old
                G[k]+=z*(min(old,cap) if eligible else old)
                paid[k]+=z*(cap if eligible else old+2)
        for data_set in (1,2):
            d=sum(sum(h*math.log(w/v) for h,w,v in zip((.55,.30,.05),x[data_set],x[0])) for x in bins.values())
            part=math.exp(d/6)
            if trial not in summary:summary[trial]={}
            summary[trial]["free_choice_instruction_ratio" if data_set==1 else "paid_instruction_ratio"]=part
            size_mult=(1+8192/65536)**.5*((1+18960/65536)*(1+20500/65536))**(-.25)
            summary[trial]["free_choice_full_link_8KiB" if data_set==1 else "paid_full_link_8KiB"]=part*size_mult
    return {"scope":"optimistic contradictory all-central gifts; Hard/tail/exp fixed, no new score data",
            "exact_domains_analytic_mass":analytic_masses(nested),"models":summary,
            "literal_fixed_8192_tile_5_lanes_8_binades_b":40*1024*20}


def main():
    started=t.stamp()
    for f in ("eik.h","template.c"):
        assert SHA((t.RUNTIME/f).read_bytes())==t.HASH[f]
    m=(HERE/"search.json").read_bytes()
    s=json.loads(m)
    truth=[z for z in s["rows"] if z["nested"]["status"]=="integer_exact"]
    assert [a["id"] for a in truth]==["regular_0_-1","regular_2_1"]
    old=s["rows"][0];assert old["id"]=="old_quadratic_cut"
    p=integrated_params(old)
    code,data,ir=source(truth,old,p)
    src=HERE/"probe.c"
    bank_data=HERE/"bank-data.c"
    src.write_bytes((code+"\n").encode("ascii"))
    bank_data.write_bytes(data.encode("ascii"))
    entries={}
    for i,c in enumerate(truth):
        for bank in ("flat","bank"):
            entries[f'{bank}_{"tanh" if i else "sigmoid"}']=c
    for n in ("integral_exact","integral_2mul_unsafe"):
        entries[n]=old
    logs=[]; als=isa_patch()
    with TemporaryDirectory(prefix=".st-layout-",dir=HERE) as tmp, ExitStack() as stack:
        work=Path(tmp)
        exact=t.compile_dll(work,t.RUNTIME/"template.c","exact"); stack.callback(t.release,exact)
        cand=compile_probe(work,src,bank_data);stack.callback(t.release,cand)
        check={}
        grid={}
        for n,c in entries.items():
            actual=t.unary(cand,n)
            lane=c["lane_number"]
            fn="tanh" if lane==2 else "exp" if lane==4 else "sigmoid"
            reference=t.unary(exact,"eik_"+fn)
            base=int(c["raw_magnitude_base"],16)
            targets=[base|(SIGN if lane==4 else 0)]
            if lane==2:targets.append(base|SIGN)
            bad,count=0,0
            witness=None
            raw=[]
            body=set()
            outside={0,SIGN,0x3f950000,0x7fc00001,0xff800000,BEGIN+0x80,BEGIN+2*(1<<23)+50}
            for initial in targets:
                for u in range(c["n"]):
                    w=initial+u
                    got,want=actual(w),reference(w)
                    assert got!=0
                    if got!=want:
                        assert n.endswith("_unsafe")
                        bad+=1
                        if witness is None:witness=[hx(w),hx(got),hx(want)]
                    count+=1
                    if not initial&SIGN or lane==4:raw.append(want)
                    body.add(w)
                outside.update((initial-1,initial+c["n"],initial+c["n"]+1))
            outside-=body
            assert count==len(body) and all(actual(w)==0 for w in outside)
            grid[n]=body|outside
            assert SHA(struct.pack(f"<{len(raw)}I",*raw))==c["exact_c_little_endian_words_sha256"]
            check[n]={"n":count,"mismatch":bad,"first":witness,"directed_outside":len(outside)}
        targets={}
        for ar in t.ARCH:
            elf,asm=t.target_obj(als,ir,ar)
            (HERE/f"layout-{ar}.s").write_bytes(asm.encode("ascii"))
            paths={}; muls={}
            for n,c in entries.items():
                addr,mem,sz,rel=als.image(elf,n)
                block=asm.split(f"\n{n}:\n")[1].split(".Lfunc_end")[0]
                muls[n]=sum(ln.strip().split()[0] in ("mul","muls") for ln in block.splitlines()
                            if ln.strip())
                if n.startswith("bank_"):
                    assert muls[n]==3  # one index*20, two rank operations
                elif n.startswith("flat_") or n.endswith("_unsafe"):
                    assert muls[n]==2
                run=getattr(als,t.ARCH[ar][3])
                f=t.unary(cand,n)
                counts={"body":Counter(),"reject":Counter()}
                for w in sorted(grid[n]):
                    got,ret=run(addr,mem,w)
                    assert got==f(w),(ar,n,hx(w),hx(got),hx(f(w)))
                    counts["body" if got else "reject"][ret]+=1
                    logs.append([ar,n,hx(w),hx(got),ret])
                paths[n]={k:t.slim_hist(v) for k,v in counts.items()}
                assert paths[n]["body"]["n"]==check[n]["n"]
                assert paths[n]["reject"]["n"]==check[n]["directed_outside"]
            assert sz[".rodata"]==6*20
            targets[ar]={"paths":paths,"ELF_sha256":SHA(elf),"assembly_sha256":SHA(asm.encode("ascii")),
                         "sizes":sz,"relocations":rel,"static_low_mul_mnemonics":muls}
    rdata=b"".join(json.dumps(x,separators=(",",":")).encode()+b"\n" for x in logs)
    gz=gzip.compress(rdata,mtime=0)
    (HERE/"target-trace.jsonl.gz").write_bytes(gz)
    r={"started":started,"end":t.stamp(),"seed":None,"search_receipt_sha256":SHA(m),
       "sources":{"emitter_sha256":SHA((HERE/"layout.py").read_bytes()),"probe_c_sha256":SHA(src.read_bytes()),
                  "bank_data_c_sha256":SHA(bank_data.read_bytes()),
                  "companion_IR_sha256":SHA(ir.encode("ascii")),"previous_interpreter_sha256":SHA(t.TRACE.read_bytes()),
                  "exact_template_sha256":t.HASH["template.c"],"header_sha256":t.HASH["eik.h"],
                  "public50_trace_sha256":t.HASH["history"],"official_kit":"5a32428ad4aa23bce737d50a738ace24ddeeed2e",
                  "public50_trace_repo_commit":"c7c132f4513e9b87575578536242d787c9d26813"},
       "host":{"python":sys.version,"platform":platform.platform(),"cpu":os.getenv("PROCESSOR_IDENTIFIER"),
               "gcc":sp.check_output([os.environ.get("CC","gcc"),"--version"],text=True).splitlines()[0],
               "llvm":als.llvm.llvm_version_info},
       "actual_c_Host":check,"two_multiply_indexed_bytes_per_row":20,
       "exact_integral_fixed_row":p,"targets":targets,
       "budget":layout_budget(truth,targets),
       "trace":{"rows":len(logs),"raw_sha256":SHA(rdata),"gzip_sha256":SHA(gz)},
       "scope":"proof-only C exports + companion ISA replay, no pinned C frontend/full verification/score."
    }
    (HERE/"layout.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print(json.dumps({"host":check,"dual":{a:{f:v["body"] for f,v in p["paths"].items()}
                                               for a,p in targets.items()},"budget":r["budget"]},indent=2))


if __name__=="__main__":
    main()
