"""Exact-c, representability obstruction and same-word ISA cost diagnostics."""
from collections import Counter, defaultdict
import ctypes as C
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import gzip
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import time

import llvmlite.binding as llvm
import numpy as np

from emit import HERE,S,Y0,Y1,X0,X1,ENTRIES,write
from verify import build_trace,PINNED,RT
import budget

FRAC=1<<23
Q=1<<32
N_BITS=(24,28,32,36)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def real(w):
    e=((w>>23)&255)-150
    m=(w&(FRAC-1))|FRAC
    return (m if w<S else -m)*F(2)**e


def coeff(z):
    y=real(z)
    with localcontext() as c:
        c.prec=74
        x=D(2*y.numerator)/y.denominator
        assert F(x)==2*y
        a=x.exp()
        u,v=map(F,(a.next_minus(),a.next_plus()))
    def nc(z):
        return Q*(z-1)/(y*(z+1))
    l,h=nc(u),nc(v)
    o=int(l)
    assert o==int(h) and 0<o<Q
    return o


def margin(fn,w):
    # Adjacent *output* floats, including asymmetric spacing at powers of 2.
    # Closed intervals enlarge RNE bins: ties need not be decided for NO_A.
    z=w&(S-1)
    c=real(z)
    lo,hi=(c+real(z-1))/2,(c+real(z+1))/2
    if fn=="sp":
        return (2*lo-1,2*hi-1)
    if fn=="sm":
        return (1-2*hi,1-2*lo)
    return lo,hi


def fibres(lib,ref,natural):
    out={}
    witness={}
    changes={}
    for z in natural:
        e=(z>>23)-127
        y=real(z)
        t,s,q=ref("tanh",z),ref("sigmoid",z+FRAC),ref("sigmoid",(z+FRAC)|S)
        vals={"tm":t,"sp":s,"sm":q}
        if e not in out:
            out[e]={k:Counter(n=0) for k in (*vals,"joint")}
            changes[e]={k:set() for k in vals}
        lim={k:margin(k,w) for k,w in vals.items()}
        for k,w in vals.items():
            chart=(w>>23)-127
            changes[e][k].add(chart)
        lim["joint"]=(max(a for a,b in lim.values()),min(b for a,b in lim.values()))
        for k,(a,b) in lim.items():
            assert a<=b
            out[e][k]["n"]+=1
            for B in N_BITS:
                l=max(0,-((-a*(1<<B)/y)//1))
                h=min((1<<B)-1,(b*(1<<B)/y)//1)
                if l>h:
                    out[e][k][f"no_Q{B}"]+=1
                    idx=f"{k}/Q{B}"
                    witness.setdefault(idx,dict(y_word=hex(z),outputs={m:hex(w) for m,w in vals.items()},
                                      coefficient_integer_inclusive=[l,h],
                                      product_interval=[str(a),str(b)], y_real=str(y)))
    return out,{e:{k:sorted(v) for k,v in x.items()} for e,x in changes.items()},witness


def host(path):
    for p,v in PINNED.items():
        assert sha(p)==v
    lib=path/"att.dll"
    cc=os.environ.get("CC","gcc")
    env=os.environ | {k:str(path) for k in ("TMP","TEMP","TMPDIR")}
    subprocess.run([cc,"-std=c11","-O2","-ftrapv","-pedantic-errors","-static-libgcc",
                    "-ffreestanding","-fno-builtin","-shared","-include",str(RT/"eik.h"),
                    str(HERE/"probe.c"),str(RT/"template.c"),"-o",str(lib)],
                   check=True,cwd=HERE,env=env,timeout=30)
    d=C.CDLL(str(lib))
    for n in (*ENTRIES,"eik_sigmoid","eik_tanh"):
        q=getattr(d,n)
        q.argtypes=(C.c_uint32,)*(2 if n in ENTRIES else 1)
        q.restype=C.c_uint32
    return d


def info(f,w):
    mag=w&(S-1)
    hi=Y1 if f=="tanh" else X1
    outside=not X0<=mag<hi
    y=mag-(FRAC if f=="sigmoid" else 0)
    if outside:
        return None,None
    p="tanh" if f=="tanh" else ("sigmoid+" if w<S else "sigmoid-")
    return y,p


def make_words(old):
    # A deterministic grid based only on the raw input domain, then primitive
    # boundaries. Historical old words are appended solely for paired CHECK.
    zall={y+i for y in range(Y0,Y1,1<<14) for i in (0,511,8191,16383)}
    for e in range(-6,2):
        z=(127+e)<<23
        zall.update(x for x in range(z-4,z+5) if Y0<=x<Y1)
    x=Y1-1
    zall.update(range(x-32,x+1))
    words={f:{0,1,S,S|1,0x7f800000,0x7f800001,0x7fc00200,0xff800000,0xffffffff,
              X0-1,X0,X0|S,Y1,Y1|S,X1,X1|S} for f in ("sigmoid","tanh")}
    for y in zall:
        for s in (0,S):
            words["tanh"].add(y|s)
            words["sigmoid"].add((y+FRAC)|s)
    for (t,f),seq in old.items():
        if f!="exp":
            words[f].update(w for w,c in seq)
    return sorted(zall),{f:sorted(v) for f,v in words.items()}


def native(lib,natural,words):
    refs={}
    coeffs={}
    def ref(f,w):
        if (f,w) not in refs:
            refs[f,w]=getattr(lib,"eik_"+f)(w)
        return refs[f,w]
    mathem,chart,witness=fibres(lib,ref,natural)
    out={}
    state={}
    failed={}
    for name in ENTRIES:
        p,fn=name.split("_",1)
        fncall=getattr(lib,name)
        stats=Counter()
        cases=[]
        for w in words[fn]:
            z,c=info(fn,w)
            if z is None:
                args=w,0
            else:
                if z not in coeffs:
                    coeffs[z]=coeff(z)
                a=coeffs[z]
                m=(z&(FRAC-1))|FRAC
                v=(m*a)>>24
                args=w,(v if p=="av" else a)
            got=fncall(*args)
            exact=ref(fn,w)
            assert got==0 if z is None else (not got or got==exact), (name,hex(w),hex(got),hex(exact))
            status="outside" if z is None else c+("/ok" if got else "/retry")
            stats[status]+=1
            cases.append((*args,got,status))
            if z is not None and got==0:
                failed.setdefault(f"{name}/{c}",dict(w=hex(w),given=args[1],exact_c=hex(exact)))
        out[name]=cases
        state[name]=stats
    return out,state,failed,dict(fibres=mathem, output_bands=chart,no_coefficient_witness=witness),len(refs)


def costs(v):
    return dict(n=len(v),min=min(v),max=max(v),mean=sum(v)/len(v))


def elfcheck(cases):
    tr=build_trace()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    out={}
    cnt={}
    for name,triple,cpu,feat,run in (
        ("rv32im","riscv32-unknown-elf","generic-rv32","+m,-c",tr.rv32),
        ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",tr.thumb),
    ):
        tm=llvm.Target.from_triple(triple).create_target_machine(cpu=cpu,features=feat,opt=2,
                                                                reloc="static",codemodel="small")
        m=llvm.parse_assembly((HERE/"probe.ll").read_text(encoding="ascii"))
        m.triple=mstr=triple
        m.data_layout=str(tm.target_data)
        m.verify()
        pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(m,pb)
        obj=tm.emit_object(m)
        asm=HERE/f"probe-{name}.s"
        asm.write_text(tm.emit_assembly(m),encoding="ascii",newline="\n")
        counts={}
        raw=bytearray()
        for i,(symbol,rows) in enumerate(cases.items()):
            st,ms,sections,rel=tr.image(obj,entry_symbol=symbol)
            c=defaultdict(list)
            for w,a,expected,tag in rows:
                try:
                    r,n=run(st,ms,w,a)
                except Exception as e:
                    raise RuntimeError((name,symbol,hex(w),a)) from e
                assert r==expected,(name,symbol,hex(w),a,hex(r),hex(expected))
                cnt[name,symbol,w]=(r,n)
                c[tag].append(n)
                raw.extend(struct.pack("<5I",i,w,a,r,n))
            counts[symbol]={k:costs(v) for k,v in sorted(c.items())}
        trace=HERE/f"probe-{name}.bin.gz"
        trace.write_bytes(gzip.compress(raw,mtime=0))
        out[name]=dict(retired=counts,sections=sections,relocs=rel,trace=trace.name,
                      trace_sha256=sha(trace),trace_raw_sha256=hashlib.sha256(raw).hexdigest(),
                      trace_records=len(raw)//20,elf_sha256=hashlib.sha256(obj).hexdigest(),asm_sha256=sha(asm))
    return out,cnt


def project(frozen,cnt):
    old,old_n,full,proposal,means,hard,size=frozen
    base=budget.score(means,hard,size)
    by_shape={}
    for tag in ("ac","av"):
        def ratio(extras,get_best,free_exit):
            v={}
            for (t,f),seq in old.items():
                key=(t,f)
                if f=="exp":
                    v[key]=means[key]
                    continue
                hist=old_n[key]
                rs=np.array([cnt[t,tag+"_"+f,x] for x,_ in seq])
                ok,n=(rs[:,0]!=0),rs[:,1]
                inside=proposal[key]
                saving=np.where(ok,n+extras-hist,0.) if get_best else (n+extras-ok*hist)
                if get_best:
                    saving=np.minimum(saving,0.)
                v[key]=means[key]+saving@inside
                if not free_exit:
                    v[key]+=n@(full[key]-inside)
            return budget.score(v,hard,size)/base
        qs={}
        for name,x,y in (("free_choice_no_exit",True,True),
                         ("charge_inside_no_exit",False,True),("charge_all",False,False)):
            qs[name]=ratio(0.,x,y)
        qs["free_choice_with_4_insn_evaluator"]=ratio(4.,True,True)
        by_shape[tag]=qs
    return by_shape


def main():
    start=time.monotonic()
    write()
    frozen=budget.data()
    natural,words=make_words(frozen[0])
    with TemporaryDirectory(dir=HERE,prefix="verify-") as p:
        lib=host(Path(p))
        cases,states,fail,mathd,ref_count=native(lib,natural,words)
        if os.name=="nt":
            import _ctypes
            _ctypes.FreeLibrary(lib._handle)
        del lib
    abi,cnt=elfcheck(cases)
    proxies=project(frozen,cnt)
    d=dict(status="PASS", pinned={p.name:v for p,v in PINNED.items()},llvm=list(llvm.llvm_version_info),
           sources={n:sha(HERE/n) for n in ("probe.c","probe.ll","emit.py","check.py","budget.py","budget.json")},
           read_only_helpers={n:sha(HERE.parent/"inverse-atlas"/n) for n in ("build_atlas.py","verify.py")},
           exact_c_distinct_references=ref_count,natural_common_y_words=len(natural),
           native_states=states,first_handoff=fail,representability=mathd,
           target=abi,raw_trace_format="LE32 entry index (ac_tanh,ac_sigmoid,av_tanh,av_sigmoid),w,given,ret,retired",
           free_evaluator_proxy=proxies,wall_seconds=time.monotonic()-start)
    (HERE/"receipt.json").write_text(json.dumps(d,indent=2)+"\n",encoding="ascii")
    print(json.dumps(dict(refs=ref_count,witness=mathd["no_coefficient_witness"].get("sm/Q32"),
                          costs={x:r["retired"] for x,r in abi.items()},proxies=proxies,
                          wall_seconds=d["wall_seconds"]),indent=2))


if __name__=="__main__":
    main()
