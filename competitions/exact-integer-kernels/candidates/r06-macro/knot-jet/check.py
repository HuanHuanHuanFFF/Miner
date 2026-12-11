"""Native exact-c comparisons, same-word retirement, and isolated free warp control."""

from collections import Counter, defaultdict
import ctypes as ct
from fractions import Fraction as F
import gzip
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import struct
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic
from zipfile import ZipFile

from design import GUARD, HERE, HI, LO, N, Q, SIGN, U, rawval, save, sha

ROOT=HERE.parents[4]
KIT=ROOT/".runtime/eik-r01"
MOD=HERE.parent/"modular-rank-lift/common.py"
DEV=HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
DEV_SHA="23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
REF="88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
UINT=ct.c_uint32
TAGS=("hit","rounding_decline","seam","wrong_unchecked")


def module(file,name,pin):
    assert sha(file.read_bytes())==pin
    s=importlib.util.spec_from_file_location(name,file)
    m=importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def helpers():
    return module(MOD,"kj_isa_helper","532800042611877a4fa3935d750454b5170f639db124972e6a352ec8dab6fd7d")


def development():
    assert sha(DEV.read_bytes())==DEV_SHA
    with ZipFile(DEV) as arc:
        bz=arc.read("r05-public-portfolio.jsonl.gz")
        meta=json.loads(arc.read("r05-public-portfolio.json"))
    assert sha(bz)==meta["raw_sha256"] and meta["source_sha256"]["50"]==REF
    hist=defaultdict(dict)
    for line in gzip.decompress(bz).splitlines():
        target,f,w,y,c=json.loads(line)
        if f=="exp":
            hist[target,f][int(w,16)]=(int(y,16),c["50"])
    assert set(hist)=={("rv32im","exp"),("thumbv6m","exp")}
    assert all(len(h)==6728 for h in hist.values())
    assert hist["rv32im","exp"].keys()==hist["thumbv6m","exp"].keys()
    return hist,meta


def both_isa(h):
    src=h.t.TRACE.read_bytes()
    assert sha(src)=="be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    # Same loader and instruction decoder as the original diagnostic.
    # Initialize r1/a1 only, to pass the free weight in the second ABI register.
    a=h.isa()
    for name,reg,line in (
        ("rv32",11,"    r[1], r[2], r[10] = STOP, STACK, word"),
        ("thumb",1,"    r[0], r[13], r[14] = word, STACK, STOP | 1"),
    ):
        # h.isa() compiles the source from text, so take the source bodies
        # directly from that pinned file plus its frozen Thumb additions.
        s=src.decode("utf-8")
        if name=="thumb":
            marker="        elif h & 0xf800 == 0x4800:"
            extra="""        elif h & 0xff00 == 0xb200:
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
            assert s.count(marker)==1
            s=s.replace(marker,extra+marker)
        hdr=f"def {name}(start, maps, word):"
        start=s.index(hdr)
        stop=s.find("\ndef ",start+1)
        assert stop>start
        s=s[start:stop].replace(hdr,f"def {name}(start, maps, word, weight=0):")
        assert s.count(line)==1
        s=s.replace(line,line+f"\n    r[{reg}] = weight")
        exec(compile(s,str(h.t.TRACE),"exec"),a.__dict__)
    return a


def state(w,bank):
    mag=w&(SIGN-1)
    if not LO<=mag<HI:
        return "outside",0,0,0
    x=((mag&0x7fffff)+(1<<23))<<((mag>>23)-122)
    j,r=divmod(SIGN-x if w&SIGN else SIGN+x,N)
    a,b=bank[j:j+2]
    if a>>27!=b>>27:
        return "seam",0,0,0
    v=(r+32)//64
    z=v-65536
    a0=((1<<32)-1-z*z)//(1<<15) if abs(z)<65536 else 0
    d=(a0//64)*(z//32)*683
    assert -(1<<31)<=d<1<<31
    t=4*r-a0-d//(1<<22)
    assert 0<=t<=4*r<U
    val=(a%Q)+(b-a)*t//U+8
    ans=(((a>>27)+111)<<23)+val//16
    if (val-GUARD)%16>=16-2*GUARD:
        return "rounding_decline",0,ans,t
    return "hit",ans,ans,t


def reference_witness(w,wrong,out):
    x=rawval(w&(SIGN-1))/16
    n=s=F(1)
    for i in range(1,28):
        n*=x/i
        s+=n
    h=s+n*x/28/(1-x/29)
    a,b=s**16,h**16
    if w&SIGN:
        a,b=1/b,1/a
    y=rawval(out)
    assert wrong!=out and (rawval(out-1)+y)/2<a<=b<(y+rawval(out+1))/2
    return {"input":f"{w:08x}","unchecked":f"{wrong:08x}","exact_c_and_rational":f"{out:08x}"}


def grid(old):
    ws=set(old)
    for s in (0,SIGN):
        for j in range(1,257):
            k=j.bit_length()-1
            w=((k+122)<<23)+(j<<(23-k))-(1<<23)
            assert rawval(w)==F(j,32)
            ws.update((w+d)|s for d in (-33,-32,-2,-1,0,1,2,32,33))
        ws.update(s|w for w in (0,1,0x7fffff,0x800000,0x7f7fffff,0x7f800000,0x7f800001,0x7fffffff))
    return sorted(ws)


def host(h,bank,words):
    h.checks()
    cc=os.environ.get("CC","gcc")
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
           "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-include",str(KIT/"eik.h")]
    tiles=[((LO+(e<<23)+m)|sgn,8192) for e in range(8) for sgn in (0,SIGN)
           for m in (0x128000,0x534000)]
    grid_ct, outcomes, states=Counter(),Counter(),{}
    first=None
    with TemporaryDirectory(prefix="knot-jet-",dir=ROOT/".runtime") as td:
        d=Path(td)
        file=d/("kj.dll" if os.name=="nt" else "kj.so")
        env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),str(d))
        for k,src in (("probe",HERE/"probe.c"),("verify",HERE/"verify.c"),("ref",KIT/"template.c")):
            strict=["-Wall","-Wextra","-Werror","-pedantic-errors"] if k!="ref" else []
            sp.run([cc,*flags,*strict,"-fPIC","-c",str(src),"-o",f"{k}.o"],
                   check=True,cwd=d,env=env,timeout=35)
        sp.run([cc,"-shared",*(["-static-libgcc"] if os.name=="nt" else []),
                "probe.o","verify.o","ref.o","-o",str(file)],check=True,cwd=d,env=env,timeout=35)
        dll=ct.CDLL(str(file))
        try:
            exp,unchecked,closed,exact=(
                h.t.unary(dll,n) for n in ("kj_exp","kj_unchecked","kj_closed","eik_exp"))
            free=dll.kj_gift
            free.argtypes=[UINT,UINT]
            free.restype=UINT
            sweep=dll.kj_sweep
            sweep.argtypes=[UINT,UINT,ct.POINTER(UINT),ct.POINTER(UINT)]
            sweep.restype=UINT
            for lo,n in tiles:
                c,w=(UINT*4)(),(UINT*3)()
                assert sweep(lo,n,c,w)==0 and sum(c[:3])==n
                outcomes.update(dict(zip(TAGS,c,strict=True)))
                if w[0] and first is None:
                    first=reference_witness(*w)
            for w in words:
                tag,y,u,v=state(w,bank)
                ex=exact(w)
                assert exp(w)==free(w,v)==y and unchecked(w)==u,(hex(w),tag)
                assert (not y or y==ex) and closed(w)==ex,(hex(w),tag)
                grid_ct[tag]+=1
                states[w]=(tag,y,v,ex)
        finally:
            h.t.release(dll)
    assert first and outcomes["hit"]
    return states,{"exact_c_complete_tiles":[[f"{w:08x}",n] for w,n in tiles],
                   "tiles_outcomes":dict(outcomes),"unchecked_witness":first,
                   "grid_counts":dict(grid_ct),"grid_words":len(words),
                   "grid_actual_exact_c_fallbacks":len(words)-grid_ct["hit"],
                   "host_compiler":sp.check_output([cc,"--version"],text=True).splitlines()[0],
                   "host":platform.platform(),"flags":flags,
                   "reference_sha256":sha((KIT/"template.c").read_bytes()),
                   "harness_sha256":sha((HERE/"verify.c").read_bytes())}


def target(h,states,hist,ir):
    isa=both_isa(h)
    out,raw={},[]
    for a,(_,_,_,emu) in h.t.ARCH.items():
        elf,asm=h.t.target_obj(isa,ir.decode("ascii"),a)
        asm=asm.encode("ascii")
        (HERE/f"probe-{a}.s").write_bytes(asm)
        call=getattr(isa,emu)
        pc,m,sz,rl=isa.image(elf,"kj_exp")
        pf,mf,z2,r2=isa.image(elf,"kj_gift")
        assert sz==z2 and rl==r2 and sz[".rodata"]==2052
        path=defaultdict(Counter)
        gpath=defaultdict(Counter)
        pairs=[]
        for w,(tag,y,v,ex) in states.items():
            got,n=call(pc,m,w)
            gifted,k=call(pf,mf,w,v)
            assert got==gifted==y,(a,hex(w),tag)
            path[tag][n]+=1
            gpath[tag][k]+=1
            ref=hist[a,"exp"].get(w)
            if ref and y:
                assert ref[0]==y==ex
                pairs.append((n,k,ref[1]))
            raw.append([a,f"{w:08x}",tag,f"{y:08x}",n,k,None if not ref else ref[1]])
        out[a]={"paths":{t:h.t.slim_hist(v) for t,v in path.items()},
                "gift_paths":{t:h.t.slim_hist(v) for t,v in gpath.items()},
                "same_word_hit_count":len(pairs),"both_probe_sections":sz,
                "elf_sha256":sha(elf),"asm_sha256":sha(asm),
                "raw_gift_50_hits_mean":[sum(q)/len(q) for q in zip(*pairs)],
                "raw_gift_faster_hits":[sum(p[i]<p[-1] for p in pairs) for i in (0,1)]}
    b="".join(json.dumps(r,separators=(",",":"))+"\n" for r in raw).encode("ascii")
    z=gzip.compress(b,mtime=0)
    (HERE/"trace.jsonl.gz").write_bytes(z)
    return out,{"plain_sha256":sha(b),"gzip_sha256":sha(z),"rows":len(raw),
                "entry_replays":2*len(raw),"llvm":isa.llvm.llvm_version_info}


def costs(hist,meta,t):
    # No scoring, Hard or confirmation inputs/aggregates. Cite old footprint
    # numbers only; charge exact same dev words, not just accepted calls.
    z=(HERE/"trace.jsonl.gz").read_bytes()
    assert sha(z)==t["gzip_sha256"]
    rows={}
    for line in gzip.decompress(z).splitlines():
        a,w,tag,y,n,k,c0=json.loads(line)
        rows[a,int(w,16)]=(tag,int(y,16),n,k,c0)
    sz=(HERE.parent/"footprint-budget/result.json").read_bytes()
    assert sha(sz)=="839eb3161125cfdddd604e1a2cef224382dcb1ed1a1ffb3c872472e23ae61bf8"
    adj=math.prod((65536+8192)/(65536+n) for n in json.loads(sz)["base_total_linked_bytes"].values())**.25
    central=module(HERE.parent/"central-budget/screen.py","kj_dev_weights",
                   "aa275c653fbbf93dbae82e57238cb63612eecc4dd77358756fb59b6e1543260a")
    weights={}
    for (a,f),b in hist.items():
        xs=[(w,n) for w,(_,n) in b.items()]
        ws=central.measure(central.strata(xs),f,lambda f,s:None)
        weights[a,f]=dict(zip(b,ws.tolist(),strict=True))
        prev=meta["targets"][a]["lanes"][f]["per_source"]["50"]
        for i in range(3):
            assert abs(sum(n*v[i] for (_,n),v in zip(xs,ws,strict=True))-prev[i])<2e-11
    out={}
    for mode in ("raw_paid","gift_warp_paid","gift_warp_free_choose","zero_cost_all_in_scope_exp"):
        ratios=[]
        for (a,f),b in hist.items():
            p=[[],[],[]]
            q=[[],[],[]]
            for w,(y,n) in b.items():
                tag,u,x,g,v=rows[a,w]
                assert n==v and (not u or u==y)
                if mode=="raw_paid":
                    new=x if u else x+n
                elif mode=="gift_warp_paid":
                    new=g if u else g+n
                elif mode=="gift_warp_free_choose":
                    new=min(g,n) if u else n
                else:
                    new=0 if tag!="outside" else n
                for i,wg in enumerate(weights[a,f][w]):
                    p[i].append(wg*n)
                    q[i].append(wg*new)
            ratios.extend((math.fsum(y)/math.fsum(x))**(v/6)
                          for x,y,v in zip(p,q,(.55,.30,.05),strict=True))
        out[mode]=adj*math.prod(ratios)
    return {"whole_8KiB_size_factor":adj,"footprint_sha256":sha(sz),"ratios":out,
            "scope":"Conditional developer proxy with old cost on declines. No target exact-c fallback or Hard inputs/summary; other two functions unchanged. Last mode gifts all in-domain exp outputs at zero cost."}


def main():
    start=monotonic()
    em=(HERE/"emit.json").read_bytes()
    uu=json.loads(em)
    ir=(HERE/"probe.ll").read_bytes()
    data=(HERE/"knots.u32le").read_bytes()
    d=(HERE/"design.json").read_bytes()
    assert sha(ir)==uu["ir_sha256"] and sha((HERE/"probe.c").read_bytes())==uu["c_sha256"]
    assert sha(d)==uu["design_sha256"] and sha(data)==json.loads(d)["binary_sha256"]
    b=struct.unpack("<513I",data[:2052])
    h=helpers()
    hist,meta=development()
    s,hr=host(h,b,grid(hist["rv32im","exp"]))
    print("native",hr["tiles_outcomes"],hr["grid_counts"],flush=True)
    r,t=target(h,s,hist,ir)
    g=costs(hist,meta,t)
    save("check.json",{"driver_sha256":sha(Path(__file__).read_bytes()),"emit_sha256":sha(em),
                      "development_archive_sha256":DEV_SHA,"development_trace_sha256":meta["raw_sha256"],
                      "host":hr,"target":r,"trace":t,"price":g,"wall_seconds":monotonic()-start})
    for a,u in r.items():
        print(a,"hits",u["same_word_hit_count"],"means",u["raw_gift_50_hits_mean"],
              "faster hits",u["raw_gift_faster_hits"])
    print(g)


if __name__=="__main__":
    main()
