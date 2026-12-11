"""Same-word GCC/exact-c/ELF feedback and *total-footprint* design envelopes."""
from collections import Counter,defaultdict
import ctypes as CT
from decimal import Decimal as D, ROUND_FLOOR, localcontext
from fractions import Fraction as F
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from zipfile import ZipFile

import llvmlite.binding as llvm
import numpy as np

from emit import HERE, LO, HI, C, REC, Q, E, MASK, ENTRIES, write, log_box
from verify import build_trace, PINNED, RT
sys.path.insert(0,str(HERE.parent/"central-budget"))
import screen as oldmodel

S=1<<31
U=1<<23
FOOT=HERE.parent/"footprint-budget/result.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inside(w):
    return LO <= (w&(S-1)) < HI


def xfrac(w):
    f=F((w&(U-1))|U)
    x=f*F(2)**(((w>>23)&255)-150)
    return -x if w>=S else x


def norm(w):
    if not inside(w):
        return 0
    # Decimal is only for the optimistic endpoint input, not the real core.
    # Pad the quotient at >60 decimal places before directed floor.
    with localcontext() as c:
        c.prec=93
        f=xfrac(w)
        z=D(f.numerator)/f.denominator
        l=D(2).ln()
        n=int((z/l).to_integral_value(rounding=ROUND_FLOOR))
        # Avoid introducing a second log approximation in the endpoint:
        # scale the directly correctly rounded exp by the exact power of 2.
        p=z.exp()
        a,b=F(p.next_minus())*F(2)**(31-n), F(p.next_plus())*F(2)**(31-n)
        y=int(a)
        assert y==int(b) and Q<=y<1<<32
        return y


def model(w,t,naked=False):
    if not inside(w):
        return 0
    m=(w&(U-1))|U
    x=m << (((w>>23)&255)-122)
    q=((x>>16)*REC)>>27
    n=q if w<S else -q-1
    r=((x*8 if w<S else -x*8) - n*C - (3 if w>=S else 0))&MASK
    if r>=C-3:
        return 1
    pvals=[]
    for k,j in ((1,29),(3,25)):
        p=r>>j
        tab=t[f"log{k}"]
        p+=r>=tab[p+1]
        r-=tab[p]
        pvals.append(p)
    u=r>>17
    record=t["bias"][u+1]
    b=(8*(record>>18)+(r&131071))>=131072
    p=u+b
    v=r+((p*(r>>1))>>13)-(t["bias"][p]&262143)
    assert 0<=v<1<<26
    a=t["prod12"][(pvals[0]<<4)|pvals[1]]
    assert 1<<21<=a<1<<22
    ah,al=a>>6,a&63
    bh,bl=v>>10,v&1023
    y=(a<<10)+((ah*bh)>>5)+((ah*bl+((al*bh)<<4))>>15)
    assert Q<=y<1<<32
    if not naked and ((y+128)&255)>=257-E:
        return 2
    return ((n+126)<<23)+((y+128)>>8)


def statuses(v):
    return {0:"outside",1:"reduction",2:"rounding"}.get(v,"hit")


def mkhost(path):
    for p,v in PINNED.items():
        assert sha(p)==v
    wrap=path/"wrapper.c"
    wrap.write_text("""\
uint32_t blk_exp(uint32_t w);
uint32_t run_exp(uint32_t w)
{
    uint32_t y=blk_exp(w);
    return y>2u ? y : eik_exp(w);
}
""",encoding="ascii")
    dll=path/"blk.dll"
    env=os.environ | {k:str(path) for k in ("TMP","TEMP","TMPDIR")}
    cc=os.environ.get("CC","gcc")
    subprocess.run([cc,"-std=c11","-O2","-ftrapv","-static-libgcc","-pedantic-errors",
                    "-ffreestanding","-fno-builtin","-shared","-include",str(RT/"eik.h"),
                    str(HERE/"probe.c"),str(wrap),str(RT/"template.c"),"-o",str(dll)],
                   check=True,cwd=HERE,env=env,timeout=30)
    x=CT.CDLL(str(dll))
    for n in (*ENTRIES,"eik_exp","run_exp"):
        f=getattr(x,n)
        f.argtypes=(CT.c_uint32,)*(2 if n=="blk_ideal" else 1)
        f.restype=CT.c_uint32
    return x


def archived():
    p=oldmodel
    assert sha(p.ZIP)==p.ZIP_SHA
    rows=defaultdict(list)
    with ZipFile(p.ZIP) as z:
        g=z.read("r05-public-portfolio.jsonl.gz")
        ready=json.loads(z.read("r05-public-portfolio.json"))
        c=json.loads(z.read("compare.json"))["champions"][p.REF]
    assert hashlib.sha256(g).hexdigest()==ready["raw_sha256"]
    assert ready["source_sha256"]["50"]==p.REF
    for line in gzip.decompress(g).splitlines():
        a,f,w,_,times=json.loads(line)
        rows[a,f].append((int(w,16),times["50"]))
    return rows,c


def sample_grid(old):
    grid={0,1,S,S|1,0x7f800000,0xff800000,0x7f800001,0xffffffff}
    for e in range(-5,4):
        for f in range(0,U,1<<15):
            for i in (0,16383,32767):
                w=((e+127)<<23)+f+i
                grid.update((w,w|S))
    for t in (LO,HI):
        for x in range(t-2,t+3):
            grid.update((x,x|S))
    # Both sides of every output exponent-reduction boundary. No old scored
    # words or hard-pool values. float here enumerates cases, not constants.
    for k in range(1,24):
        w=struct.unpack("<I",struct.pack("<f",k*math.log(2)))[0]
        for a in range(w-5,w+6):
            grid.update((a,a|S))
    for (a,f),x in old.items():
        if f=="exp":
            grid.update(w for w,_ in x)
    return sorted(grid)


def common_check(lib,words,tbl):
    d={"blk_exp":{},"blk_ideal":{}}
    stats={k:Counter() for k in d}
    witnesses={}
    for w in words:
        exp=lib.eik_exp(w)
        actual=lib.blk_exp(w)
        ideal_a=norm(w)
        control=lib.blk_ideal(w,ideal_a)
        assert actual==model(w,tbl),(hex(w),hex(actual),hex(model(w,tbl)))
        assert (actual in (0,1) and actual==control) or (actual>=2 and control==exp)
        if actual>2:
            assert actual==exp,(hex(w),hex(actual),hex(exp))
        if actual<=2:
            ran=lib.run_exp(w)
            assert ran==exp
            witnesses.setdefault(statuses(actual),dict(w=hex(w),signature=hex(exp),code=actual))
            if actual==2:
                bad=model(w,tbl,naked=True)
                if bad!=exp:
                    witnesses.setdefault("unguarded",dict(w=hex(w),wrong=hex(bad),exact=hex(exp)))
        d["blk_exp"][w]=(0,actual)
        d["blk_ideal"][w]=(ideal_a,control)
        for name,value in (("blk_exp",actual),("blk_ideal",control)):
            stats[name][statuses(value)]+=1
    return d,stats,witnesses


def stats(a):
    return dict(n=len(a),min=min(a),max=max(a),mean=sum(a)/len(a))


def isa(cases):
    tr=build_trace()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    result={}
    got={}
    for abi,triple,cpu,feats,eval in (
        ("rv32im","riscv32-unknown-elf","generic-rv32","+m,-c",tr.rv32),
        ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",tr.thumb),
    ):
        tm=llvm.Target.from_triple(triple).create_target_machine(cpu=cpu,features=feats,opt=2,
                                                                 reloc="static",codemodel="small")
        m=llvm.parse_assembly((HERE/"probe.ll").read_text(encoding="ascii"))
        m.triple=triple
        m.data_layout=str(tm.target_data)
        m.verify()
        pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(m,pb)
        obj=tm.emit_object(m)
        asm=HERE/f"probe-{abi}.s"
        asm.write_text(tm.emit_assembly(m),encoding="ascii",newline="\n")
        rows=bytearray()
        paths={}
        for i,fn in enumerate(ENTRIES):
            st,mem,sizes,relocs=tr.image(obj,entry_symbol=fn)
            vals=defaultdict(list)
            for w,(a,y) in cases[fn].items():
                try:
                    o,d=eval(st,mem,w,a) if i else eval(st,mem,w)
                except Exception as err:
                    raise RuntimeError((abi,fn,hex(w),a)) from err
                assert o==y,(abi,fn,hex(w),hex(y),hex(o))
                got[abi,fn,w]=o,d
                vals[statuses(o)].append(d)
                rows.extend(struct.pack("<5I",i,w,a,o,d))
            paths[fn]={k:stats(v) for k,v in vals.items()}
        p=HERE/f"trace-{abi}.bin.gz"
        p.write_bytes(gzip.compress(rows,mtime=0))
        result[abi]=dict(paths=paths,elf_sha256=hashlib.sha256(obj).hexdigest(),assembly_sha256=sha(asm),
                         sections=sizes,relocs=relocs,trace=p.name,trace_sha256=sha(p),
                         raw_sha256=hashlib.sha256(rows).hexdigest(),trace_records=len(rows)//20)
    return result,got


def proxy(rows,ref,got):
    def bounds(lane):
        r=oldmodel.strata(rows[lane])
        f=lane[1]
        both=oldmodel.measure(r,f,lambda f,s:None)
        covered=oldmodel.measure(r,f,lambda f,s: (2.**-5,16.) if f=="exp" else (0.,0.))
        return both,covered
    maps={p:bounds(p) for p in rows}
    means={p:np.array([i for _,i in seq])@maps[p][0] for p,seq in rows.items()}
    def score(m,sz):
        v=[]
        for (t,f),x in m.items():
            hard=ref["targets"][t]["functions"][f]["hard"]
            v.append(float(np.log(x)@oldmodel.WEIGHTS)+.1*math.log(hard["mean"])
                     +.1*math.log1p(max(0.,hard["p999"]-20*x[0])/1e6))
        return math.exp(sum(v)/6)*math.prod((1+n/65536)**.25 for n in sz)
    legacy=tuple(ref["bytes"][t] for t in oldmodel.TARGETS)
    baseline=score(means,legacy)
    fp=json.loads(FOOT.read_bytes())
    assert fp["base_total_linked_bytes"]==dict(zip(oldmodel.TARGETS,legacy))
    each_size=tuple(q["total_linked_code_plus_tables_each_target"] for q in fp["scenarios"][:4])
    res={}
    for fn in ENTRIES:
        r={}
        for scenario in ("free_choice_no_exit","free_misses_no_exit","charge_inside","charge_full"):
            v={}
            means_by_target={}
            for (t,f),seq in rows.items():
                j=t,f
                if f!="exp":
                    v[j]=means[j]
                    continue
                un,inn=maps[j]
                new=np.array([got[t,fn,w] for w,o in seq])
                old=np.array([o for w,o in seq])
                ok,ii=new[:,0]>2,new[:,1]
                diff=ii-old
                if scenario=="free_choice_no_exit":
                    delta=np.where(ok,np.minimum(diff,0),0)
                elif scenario=="free_misses_no_exit":
                    delta=np.where(ok,diff,0)
                else:
                    delta=ii-np.where(ok,old,0)
                v[j]=means[j]+delta@inn
                means_by_target[t]={"old":means[j].tolist(),"new":v[j].tolist(),"certified_mass":(ok@un).tolist()}
                if scenario=="charge_full":
                    v[j]+=ii@(un-inn)
                    means_by_target[t]["new"]=v[j].tolist()
            r[scenario]={"same_whole_size_ratio":score(v,legacy)/baseline,"means":means_by_target,
                         "hypothetical_total_bytes_each_target":{
                            n:score(v,(n,n))/baseline for n in each_size}}
        res[fn]=r
    return dict(baseline_projected=baseline,baseline_bytes=legacy,parent_footprint_sha256=sha(FOOT),
                exp_domain_mass=maps["rv32im","exp"][1].sum(axis=0).tolist(),
                scope="comparative engineering proxy; no code-size overlay; full linked size values are hypotheses",
                variants=res)


def main():
    start=time.monotonic()
    tables,_=write()
    old,r=archived()
    cases=sample_grid(old)
    with TemporaryDirectory(dir=HERE,prefix="native-") as tmp:
        lib=mkhost(Path(tmp))
        observed,host,witness=common_check(lib,cases,tables)
        if os.name=="nt":
            import _ctypes
            _ctypes.FreeLibrary(lib._handle)
        del lib
    target,raw=isa(observed)
    model=proxy(old,r,raw)
    doc=dict(status="PASS",pinned={p.name:v for p,v in PINNED.items()},subjects=len(cases),native=host,
             witness=witness, llvm=list(llvm.llvm_version_info),target=target,paired_proxy=model,
             files={n:sha(HERE/n) for n in ("probe.c","probe.ll","emit.py","check.py","math.json")},
             helper_pins={"inverse_atlas_build_atlas":sha(HERE.parent/"inverse-atlas/build_atlas.py"),
                          "inverse_atlas_verify":sha(HERE.parent/"inverse-atlas/verify.py"),
                          "central_budget_screen":sha(HERE.parent/"central-budget/screen.py"),
                          "footprint_budget":sha(FOOT)},
             trace_schema="LE32 (entry index in ENTRIES, w, given_or_zero, result_or_status, retired)",
             wall_seconds=time.monotonic()-start)
    (HERE/"receipt.json").write_text(json.dumps(doc,indent=2)+"\n",encoding="ascii")
    print(json.dumps({"subjects":len(cases),"witness":witness,
                "instructions":{k:v["paths"] for k,v in target.items()},
                "full_package":{f:{m:d["hypothetical_total_bytes_each_target"] for m,d in x.items()}
                                for f,x in model["variants"].items()},
                "wall_seconds":doc["wall_seconds"]},indent=2))


if __name__=="__main__":
    main()
