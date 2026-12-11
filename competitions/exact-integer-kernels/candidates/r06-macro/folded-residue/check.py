"""Native exact-c comparisons and raw entry retirement, same geometry in both kernels."""

from collections import Counter, defaultdict
import ctypes as ct
from fractions import Fraction as F
import gzip
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic
from zipfile import ZipFile

from design import B, ERR, HERE, MAG_HI, MAG_LO, N, Q, SCALE, save, sha

ROOT=HERE.parents[4]
KIT=ROOT/".runtime/eik-r01"
ARC=HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
ARC_SHA="23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
REFERENCE="88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
SIGN=1<<31
M32=(1<<32)-1
U=ct.c_uint32
MODES=("crt","split")
COLLISION=(0x3f9001a1,0x3f91049f)


def helpers():
    f=HERE.parent/"modular-rank-lift/common.py"
    assert sha(f.read_bytes())=="532800042611877a4fa3935d750454b5170f639db124972e6a352ec8dab6fd7d"
    s=importlib.util.spec_from_file_location("fr_frozen_tools",f)
    t=importlib.util.module_from_spec(s)
    s.loader.exec_module(t)
    return t


def archive():
    assert sha(ARC.read_bytes())==ARC_SHA
    with ZipFile(ARC) as z:
        raw=z.read("r05-public-portfolio.jsonl.gz")
        h=json.loads(z.read("r05-public-portfolio.json"))
    assert sha(raw)==h["raw_sha256"] and h["source_sha256"]["50"]==REFERENCE
    book=defaultdict(dict)
    for line in gzip.decompress(raw).splitlines():
        a,f,w,v,n=json.loads(line)
        book[a,f][int(w,16)]=(int(v,16),int(n["50"]))
    assert book["rv32im","exp"].keys()==book["thumbv6m","exp"].keys()
    assert all(len(v)==6728 for v in book.values())
    return book,h


def case(w,rows,record=None):
    mag=w&(SIGN-1)
    if not MAG_LO<=mag<MAG_HI:
        return "outside",0,0
    s=w>>31
    x=((mag&0x7fffff)+(1<<23))<<( (mag>>23)-122 )
    j,r=divmod(x,1<<23)
    base,M,q=rows[N*s+j-1]
    if not base:
        return "seam",0,0
    r=(r-(1<<22))*(-1 if s else 1)
    z=abs(r)
    g,k=divmod(z,1<<13)
    q2=g*g+g*k//(1<<12)
    q3=21845*(((q2//32)*(z//512))//512)//(1<<21)
    t=(1<<25)+r*8+q2+(q3 if r>=0 else -q3)
    assert 0<=t<Q//30+9
    a,u=divmod(M,SCALE)
    coarse,frac=divmod(a*t,1<<11)
    off=(frac<<20)+((q%256)<<23)
    n=u*t+off
    hi,l=divmod(n,1<<32)
    assert hi+2<1<<15
    # Test the actual encoded state against the independent wide quotient.
    def fold(v):
        a,b=divmod(v,B)
        return a+b
    v=(q//256)*fold(fold(t))+fold(off)
    assert 0<=v<=M32
    d=fold(v)-fold(l)
    lift=(d+2*B+3)//B
    rest=((d+lift)*2+l//Q)%(1<<16)
    assert rest==n//Q+4
    answer=base+coarse+n//Q
    if record is not None:
        record.update(raw=f"{w:08x}", row=N*s+j-1, mantissa=M, t=t, off=off,
                      N=n, H=hi, L=f"{l:08x}", quotient=n//Q, output=f"{answer:08x}")
    if (l-ERR)%Q>=Q-2*ERR:
        return "unresolved",0,answer
    return "hit",answer,answer


def exact_val(w):
    return ((w&0x7fffff)+(1<<23))*F(2)**((w>>23)-150)


def check_witness(w,bad,y):
    assert bad!=y
    x=exact_val(w&(SIGN-1))/16
    t=s=F(1)
    for k in range(1,29):
        t*=x/k
        s+=t
    h=s+t*x/29/(1-x/30)
    lo,hi=s**16,h**16
    if w&SIGN:
        lo,hi=1/hi,1/lo
    f=exact_val(y)
    assert (exact_val(y-1)+f)/2 < lo <= hi < (f+exact_val(y+1))/2
    return {"raw_input":f"{w:08x}","unguarded":f"{bad:08x}","exact_c_and_rational":f"{y:08x}"}


def grid(w0):
    ws=set(w0)|set(COLLISION)
    for sign in (0,SIGN):
        for j in range(1,N+2):
            h=j.bit_length()-1
            w=((h+122)<<23)+(j<<(23-h))-(1<<23)
            assert exact_val(w)==F(j,32)
            ws.update(z|sign for z in range(w-3,w+4))
        ws.update(z|sign for z in (0,1,0x7fffff,0x800000,0x7f7fffff,0x7f800000,0x7f800001,0x7fffffff))
    return sorted(ws)


def host(helper,words,bank):
    helper.checks()
    cc=os.environ.get("CC","gcc")
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
           "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-include",str(KIT/"eik.h")]
    ctx=defaultdict(int)
    results={}
    first=None
    with TemporaryDirectory(prefix="exp-folded-residue-",dir=ROOT/".runtime") as p:
        work=Path(p)
        o=work/("both.dll" if os.name=="nt" else "both.so")
        env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),str(work))
        for n,src in (("c",HERE/"probe.c"),("v",HERE/"verify.c"),("r",KIT/"template.c")):
            extra=["-Wall","-Wextra","-Werror","-pedantic-errors"] if n!="r" else []
            subprocess.run([cc,*flags,*extra,"-fPIC","-c",str(src),"-o",n+".o"],cwd=work,
                           env=env,timeout=45,check=True)
        subprocess.run([cc,"-shared",*(["-static-libgcc"] if os.name=="nt" else []),
                        "c.o","v.o","r.o","-o",str(o)],cwd=work,env=env,timeout=45,check=True)
        cl=ct.CDLL(str(o))
        try:
            modes=[helper.t.unary(cl,"fr_"+n) for n in (*MODES,"unchecked","closed")]
            exact=helper.t.unary(cl,"eik_exp")
            test=cl.fr_sweep
            test.argtypes=[U,U,ct.POINTER(U),ct.POINTER(U)]
            test.restype=U
            tiles=[]
            for e in range(8):
                for sgn in (0,SIGN):
                    for mant in (0x124000,0x548000):
                        tiles.append(((MAG_LO+(e<<23)+mant)|sgn,8192))
            # A complete natural bin of high-x rows exercises the exact CRT
            # carry range, rather than only a few mantissa representatives.
            tiles.append((0xc0a00000,1<<20))
            for w,n in tiles:
                counts=(U*3)()
                mark=(U*3)()
                fail=test(w,n,counts,mark)
                assert fail==0 and counts[0]+counts[1]==n,(hex(fail),hex(w))
                for k,c in zip(("accepted","declined","unchecked_wrong"),counts,strict=True):
                    ctx[k]+=c
                if mark[0] and not first:
                    first=check_witness(*mark)
            groups=Counter()
            for w in words:
                t,y,b=case(w,bank)
                ex=exact(w)
                a,k,unchecked,full=[get(w) for get in modes]
                assert a==k==y and b==unchecked,(hex(w),hex(a),hex(k),t)
                assert (not y or y==ex) and full==ex,(hex(w),hex(y),hex(full),hex(ex),t)
                groups[t]+=1
                results[w]=(t,y,ex)
        finally:
            helper.t.release(cl)
    assert first
    pair=[]
    for w in COLLISION:
        record={}
        label,word,_=case(w,bank,record)
        assert label=="hit" and results[w]==(label,word,word)
        pair.append(record)
    a,b=pair
    assert a["L"]==b["L"]=="c73dde00" and (a["row"],a["mantissa"])==(b["row"],b["mantissa"])
    assert (a["quotient"],b["quotient"])==(93,4311)
    return results,{
        "fixed_complete_spans":[[f"{w:08x}",n] for w,n in tiles],
        "exact_c_native_spans":sum(n for _,n in tiles),
        "span_differential_both_entrypoints":dict(ctx),
        "first_bad_without_guard":first,"natural_same_row_low32_collision":pair,"grid_counts":dict(groups),
        "grid_real_native_fallbacks":len(results)-groups["hit"],
        "grid_words":len(results),"fixed_exact_c_sha256":sha((KIT/"template.c").read_bytes()),
        "fixed_eik_h_sha256":sha((KIT/"eik.h").read_bytes()),"host":platform.platform(),
        "cpu":platform.processor(),"flags":flags,
        "gcc":subprocess.check_output([cc,"--version"],text=True).splitlines()[0],
        "test_harness_sha256":sha((HERE/"verify.c").read_bytes()),
    }


def target(helper,states,old,em):
    assert sha(helper.t.TRACE.read_bytes())=="be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    isa=helper.isa()
    ir=(HERE/"probe.ll").read_bytes()
    assert sha(ir)==em["ir_sha256"]
    archs={}
    rows=[]
    for arch,(_,_,_,n) in helper.t.ARCH.items():
        elf,asm=helper.t.target_obj(isa,ir.decode("ascii"),arch)
        (HERE/f"probe-{arch}.s").write_bytes(asm.encode("ascii"))
        call=getattr(isa,n)
        ds={m:isa.image(elf,"fr_"+m) for m in MODES}
        sizes,rr=ds["crt"][2:]
        assert ds["split"][2:]==(sizes,rr)
        assert sum(v for k,v in sizes.items() if k.startswith(".rodata"))==6120
        gs={m:defaultdict(Counter) for m in MODES}
        hits=[]
        for w,(t,y,exact) in states.items():
            counts={}
            for m in MODES:
                addr,img,_,_=ds[m]
                out,c=call(addr,img,w)
                assert out==y,(m,arch,hex(w),hex(out),hex(y))
                counts[m]=c
                gs[m][t][c]+=1
            before=old[arch,"exp"].get(w)
            if before and y:
                assert y==exact==before[0]
                hits.append((counts["crt"],counts["split"],before[1]))
            rows.append([arch,f"{w:08x}",f"{y:08x}",t,*counts.values(),before[1] if before else None])
        archs[arch]={
            "object_sizes_both_probes":sizes,"object_relocations":rr,
            "asm_sha256":sha(asm.encode("ascii")),"elf_sha256":sha(elf),
            "path_counts":{m:{t:helper.t.slim_hist(h) for t,h in r.items()} for m,r in gs.items()},
            "same_word_hits":len(hits),"crt_faster_than_exact_split":sum(a<b for a,b,c in hits),
            "crt_faster_than_old":sum(a<c for a,b,c in hits),"split_faster_than_old":sum(b<c for a,b,c in hits),
            "same_word_hit_means":list(sum(r)/len(hits) for r in zip(*hits)),
        }
    b="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode("ascii")
    z=gzip.compress(b,mtime=0)
    (HERE/"trace.jsonl.gz").write_bytes(z)
    return {
        "scope":"Companion LLVM O2 ELF paths, both raw entries; no target fallback",
        "rows":len(rows),"entry_calls":2*len(rows),"trace_sha256":sha(z),"plain_sha256":sha(b),
        "llvm":isa.llvm.llvm_version_info,"targets":archs,
    }


def main():
    start=monotonic()
    d,mb=((HERE/n).read_bytes() for n in ("design.json","emit.json"))
    bank,em=json.loads(d)["bank"],json.loads(mb)
    assert em["design_sha256"]==sha(d) and em["c_sha256"]==sha((HERE/"probe.c").read_bytes())
    old,meta=archive()
    hh=helpers()
    results,nh=host(hh,grid(old["rv32im","exp"]),bank)
    print(nh["span_differential_both_entrypoints"],nh["first_bad_without_guard"],flush=True)
    nt=target(hh,results,old,em)
    save("check.json",{"emit_sha256":sha(mb),"driver_sha256":sha(Path(__file__).read_bytes()),
                       "archive_sha256":ARC_SHA,"dev_trace_sha256":meta["raw_sha256"],
                       "archive_members_opened":["r05-public-portfolio.jsonl.gz","r05-public-portfolio.json"],
                       "host":nh,"target":nt,"seconds":round(monotonic()-start,3)})
    for a,d in nt["targets"].items():
        print(a,d["object_sizes_both_probes"],d["same_word_hits"],d["same_word_hit_means"],
              {m:{k:(v["min"],v["max"]) for k,v in r.items()} for m,r in d["path_counts"].items()})


if __name__=="__main__":
    main()
