"""Host C, exact small integer certificates, and two companion ELF traces."""

from collections import Counter, defaultdict
import ctypes as ct
import gzip
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
from time import monotonic
from zipfile import ZipFile

from emit import FN, build_bank
from synth import HERE, FINE, WIDE, sha, save

ROOT=HERE.parents[4]
R05=HERE.parents[1]/"r05-resume"
KIT=ROOT/".runtime/eik-r01"
ARC=R05/"measurement/artifact-48755072668.zip"
ARC_SHA="23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
BASE="88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
HELPER=HERE.parent/"modular-rank-lift/common.py"
SIGN=1<<31
U=ct.c_uint32


def old_grid():
    assert sha(ARC.read_bytes())==ARC_SHA
    old=defaultdict(dict)
    with ZipFile(ARC) as a:
        b=a.read("r05-public-portfolio.jsonl.gz")
        d=json.loads(a.read("r05-public-portfolio.json"))
    assert d["source_sha256"]["50"]==BASE and d["raw_sha256"]==sha(b)
    for l in gzip.decompress(b).splitlines():
        t,f,w,y,n=json.loads(l)
        old[t,f][int(w,16)]=(int(y,16),n["50"])
    for f in FN:
        assert old["rv32im",f].keys()==old["thumbv6m",f].keys()
        assert len(old["rv32im",f])==6728
    return old


def raw(row,t=0):
    return (int(row["start"],16)+t)|(SIGN if row["lane_index"] in (1,3) else 0)


def nf(row):
    f=row["lane_index"]
    return f//2 if f<4 else 2


def exact_rank(row,t,ref):
    y=int(ref[nf(row)](raw(row,t)))
    increasing=-1 if row["lane_index"] in (1,3) else 1
    return increasing*(y-row["y0"])-row["carrier"]*t


def add_or_sub(row):
    return -1 if row["subtract_ramp"] else 1


def denominator(row,t):
    C=1<<row["divisor_log2"]
    return C+add_or_sub(row)*(row["divisor_ramp_coefficient"]*t//65536)


def exact_word_constraints(row,W,ref):
    cap=(1<<32)-1

    def limits(t):
        q=exact_rank(row,t,ref)
        d=denominator(row,t)
        assert q>=0 and d>0
        return q*d,min((q+1)*d-1,cap)

    last=W-1
    l0,h0=limits(0)
    l1,h1=limits(last)
    lo=max(0,(l1-h0+last-1)//last)
    hi=(h1-l0)//last
    b=row["certificate"]
    assert b["endpoint_slope_limits"]==[lo,hi]
    for i,j,d,rhs in b.get("slope_halfspaces_i_j_d_rhs",()):
        assert 0<=i<W and 0<=j<W
        assert d==i-j and rhs==limits(i)[0]-limits(j)[1]
        if d>0:
            lo=max(lo,(rhs+d-1)//d)
        elif d<0:
            hi=min(hi,rhs//d)
        elif rhs>0:
            lo=hi+1
    assert lo>hi


def cross_ratio_veto(row,W,ref):
    # Extra discriminator for smooth affine/affine maps, not a claim about
    # saturated or staircase denominators. Bound an exact constraint of
    # ANY real Mobius map using the four requested floor cells.
    step=(W-1)//3
    ts=[j*step for j in range(4)]
    q=[exact_rank(row,t,ref) for t in ts]
    a,b,c,d=q[2]-q[0],q[3]-q[1],q[1]-q[0],q[3]-q[2]
    if min(a,b,c,d)<2:
        return None
    p=((a-1)*(b-1),(a+1)*(b+1))
    r=(4*(c-1)*(d-1),4*(c+1)*(d+1))
    if p[0]>r[1] or r[0]>p[1]:
        return {"lane":row["lane"],"start":row["start"],"offsets":ts,
                "expected_residual_quotients":q,"left_protected_product":p,"right_protected_product":r}
    return None


def one_step_failure(row,ref):
    t,q,z=row["example"]
    C=1<<row["divisor_log2"]
    n=row["A"]+t*row["B"]
    d=denominator(row,t)
    q0,r=divmod(n,C)
    p=q0*abs(d-C)
    expect= n//d
    calc= q0+int(r+p>=d) if d<C else q0-int(r<p)
    assert q==expect==exact_rank(row,t,ref) and calc==z and q!=z
    return {"word":f"{raw(row,t):08x}","lane":row["lane"],"N":n,"D":d,"limb_base_C":C,
            "q0":q0,"one_correction_incorrect":calc,"integer_division_exact":expect}


def host(s,old):
    header,template=KIT/"eik.h",KIT/"template.c"
    for file,key in ((header,"header_sha256"),(template,"template_sha256")):
        assert sha(file.read_bytes())==s["reference"][key]
    cc=os.environ.get("CC","gcc")
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
           "-fsanitize=undefined","-fsanitize-undefined-trap-on-error"]
    fine=s["designs"][str(FINE)]["rows"]
    out,report={},{}
    with tempfile.TemporaryDirectory(prefix="eik-qcarry-",dir=ROOT/".runtime") as p:
        d=Path(p)
        libp=d/("diag.dll" if os.name=="nt" else "diag.so")
        env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),str(d))
        for source,tag in ((template,"fixed"),(HERE/"probe.c","probe"),(HERE/"verify.c","verify")):
            warn=[] if tag=="fixed" else ["-Wall","-Wextra","-Werror","-pedantic-errors"]
            subprocess.run([cc,*flags,*warn,"-fPIC","-include",str(header),"-c",str(source),"-o",tag+".o"],
                           cwd=d,env=env,check=True,timeout=30)
        subprocess.run([cc,"-shared",*(["-static-libgcc"] if os.name=="nt" else []),
                        "fixed.o","probe.o","verify.o","-o",str(libp)],cwd=d,env=env,check=True,timeout=30)
        lib=ct.CDLL(str(libp))
        def bind(n,a):
            symbol=getattr(lib,n)
            symbol.argtypes,symbol.restype=a,U
            return symbol
        try:
            ref=[bind("eik_"+f,[U]) for f in FN]
            probe=[bind("qc_"+f,[U]) for f in FN]
            sweep=bind("qc_sweep",[U,U,U,ct.POINTER(U)])
            closed=bind("qc_closed",[U,U])
            ws=[set(old["rv32im",f]) for f in FN]
            runs,failures,veto,ratio=[],[],0,[]
            for W in (FINE,WIDE):
                for row in s["designs"][str(W)]["rows"]:
                    mode=row["status"]
                    if mode=="no_integer_numerator":
                        exact_word_constraints(row,W,ref)
                        veto+=1
                    if W==WIDE and "carrier" in row:
                        hit=cross_ratio_veto(row,W,ref)
                        if hit:
                            ratio.append(hit)
                    if mode=="one_correction_wrong":
                        failures.append(one_step_failure(row,ref))
            for row in fine:
                f=nf(row)
                start=raw(row)
                signs=(start,start|SIGN) if f==2 else (start,)
                for b in signs:
                    ws[f].update(b+j for j in (-1,0,1,FINE//2,FINE-1,FINE,FINE+1))
                    ws[f].update(b+j for j in range(0,FINE,251))
                    if row["status"]!="exact_and_one_correction":
                        continue
                    n=U()
                    wrong=sweep(f,b,FINE,ct.byref(n))
                    assert not wrong and n.value==FINE
                    runs.append([FN[f],f"{b:08x}",n.value])
            for f,name in enumerate(FN):
                ws[f].update(sign|b for sign in (0,SIGN) for b in (
                    0,1,0x7fffff,0x800000,0x7f800000,0x7f800001,0x7fffffff))
                out[name]={}
                for w in sorted(ws[f]):
                    y=int(probe[f](w))
                    e=int(ref[f](w))
                    assert (not y or y==e) and closed(f,w)==e,(name,hex(w),hex(y),hex(e))
                    out[name][w]=(y,e)
            report={"full_host_C_sweeps":runs,"full_host_C_words":sum(a[2] for a in runs),
                    "real_closed_grid_words":sum(map(len,out.values())),
                    "real_closed_grid_exact_c_handoffs":sum(not y for r in out.values() for y,_ in r.values()),
                    "independent_LP_veto_replay_count":veto,
                    "one_correction_wrong_independent_examples":failures,
                    "additional_wide_direct_real_mobius_cross_ratio_refutations":ratio}
        finally:
            if os.name=="nt":
                from _ctypes import FreeLibrary
                FreeLibrary(lib._handle)
    return out,report|{"compiler":subprocess.check_output([cc,"--version"],text=True).splitlines()[0],
                       "flags":flags,"fixed_template_sha256":sha(template.read_bytes())}


def target(states,old,emitted):
    assert sha(HELPER.read_bytes())=="532800042611877a4fa3935d750454b5170f639db124972e6a352ec8dab6fd7d"
    spec=importlib.util.spec_from_file_location("qc_target_helper",HELPER)
    h=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    assert sha(h.t.TRACE.read_bytes())=="be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    isa=h.isa()
    ir=(HERE/"probe.ll").read_bytes()
    assert sha(ir)==emitted["ir_sha256"]
    out,rows={},[]
    for arch,(_,_,_,name) in h.t.ARCH.items():
        elf,asm=h.t.target_obj(isa,ir.decode("ascii"),arch)
        asm=asm.encode("ascii")
        (HERE/f"probe-{arch}.s").write_bytes(asm)
        ds={}
        for f in FN:
            pc,img,sizes,rel=isa.image(elf,"qc_"+f)
            costs=defaultdict(Counter)
            paired=[]
            for w,(y,expect) in states[f].items():
                v,c=getattr(isa,name)(pc,img,w)
                assert v==y,(arch,f,hex(w),hex(v),hex(y))
                m,oldcost=old[arch,f].get(w,(None,None))
                if oldcost is not None and v:
                    assert v==expect==m
                    paired.append((c,oldcost))
                group="hit+" if v and not w&SIGN else "hit-" if v else "decline"
                costs[group][c]+=1
                rows.append([arch,f,f"{w:08x}",f"{v:08x}",c,oldcost])
            ds[f]={"counts":{k:h.t.slim_hist(x) for k,x in costs.items()},
                   "same_word_paired_hits":len(paired),"same_word_faster":sum(x<o for x,o in paired),
                   "paired_means":[sum(a)/len(a) for a in zip(*paired)] if paired else None}
        assert sum(b for k,b in sizes.items() if k.startswith(".rodata"))==emitted["table_bytes"]
        out[arch]={"elf_sha256":sha(elf),"assembly_sha256":sha(asm),"sections":sizes,"relocations":rel,"functions":ds}
    t=gzip.compress("".join(json.dumps(x,separators=(",",":"))+"\n" for x in rows).encode("ascii"),mtime=0)
    (HERE/"trace.jsonl.gz").write_bytes(t)
    return {"scope":"LLVM O2 companion ELF raw to RNE or decline sentinel; target fallback not run",
            "llvm":isa.llvm.llvm_version_info,"trace_rows":len(rows),"trace_sha256":sha(t),
            "baseline_archive_sha256":ARC_SHA,"targets":out}


def main():
    start=monotonic()
    sb,eb=[(HERE/p).read_bytes() for p in ("synth.json","emit.json")]
    s,e=map(json.loads,(sb,eb))
    assert e["synth_sha256"]==sha(sb) and sha((HERE/"probe.c").read_bytes())==e["probe_sha256"]
    assert sum(bool(r[-1]) for r in build_bank(s))==e["active_rows"]
    old=old_grid()
    outputs, host_note=host(s,old)
    target_note=target(outputs,old,e)
    save("check.json",{"synth_sha256":sha(sb),"emit_sha256":sha(eb),"verify_c_sha256":sha((HERE/"verify.c").read_bytes()),
        "driver_sha256":sha(Path(__file__).read_bytes()),"host":host_note,"target":target_note,
        "wall_seconds":round(monotonic()-start,3)})
    print({k:host_note[k] for k in ("full_host_C_words","real_closed_grid_words","real_closed_grid_exact_c_handoffs",
                                   "independent_LP_veto_replay_count")})
    print("smooth affine/affine cross-ratios rejected:",len(host_note["additional_wide_direct_real_mobius_cross_ratio_refutations"]))
    for a,d in target_note["targets"].items():
        print(a,d["sections"],{f:(v["same_word_paired_hits"],v["same_word_faster"],
                {k:h["mean"] for k,h in v["counts"].items()}) for f,v in d["functions"].items()})


if __name__=="__main__":
    main()
