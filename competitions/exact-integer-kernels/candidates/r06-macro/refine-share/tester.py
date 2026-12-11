"""Shared cold-side comparators: GCC C11, target ELF, reference and path counts."""
import ctypes as ct
import gzip
import json
import os
import struct
import subprocess
import sys
import tempfile
from collections import Counter,defaultdict
from pathlib import Path
from fit import HERE,START,E,base,table,sha,dump

sys.path.insert(0,str(E))
import trial

MODES=("plain","single","color","dual")
N=1<<24
D=json.loads((HERE/"cuts.json").read_bytes())
C=json.loads((HERE/"color.json").read_bytes())
SHARED=trial.parent().helper("fused-coordinate/test.py")


def emit(mode):
    bank=C["bank"] if mode=="color" else table()
    width={"plain":0,"single":D["single_width"],"color":C["width"],"dual":D["width"]}[mode]
    phase={"plain":[],"single":D["single"],"color":C["phase"],"dual":D["phase"]}[mode]
    private=D["row"] if mode=="dual" else []
    vals=[v for pair in bank for v in pair]
    ir=trial.ir(1,struct.pack("<768I",*vals))
    src=(E/"core.c").read_text("ascii")
    arrays="static const struct cell bank[384]={\n"+"".join("    {%du,%du},\n"%tuple(p) for p in bank)+"};\n"
    for key,array in (("phase",phase),("extra",private)):
        if array:
            arrays+=f"static const int16_t {key}[{len(array)}]={{"+",".join(map(str,array))+"};\n"
            ir=f"@{key} = internal constant [{len(array)} x i16] ["+",".join("i16 "+str(x) for x in array)+"], align 2\n"+ir
    src=src.replace("/* TABLE */",arrays)
    if width:
        code="(z >> 9) & 127u"
        idx="%j = add i32 %ph, 0"
        if mode=="color":
            code="((z >> 9) & 127u) | ((r->b >> 24) & 128u)"
            idx="%tag0 = lshr i32 %B, 24\n  %tag = and i32 %tag0, 128\n  %j = or i32 %ph, %tag"
        if private:
            correction="phase[j]+extra[z>>16]"
            add="""%ap = getelementptr inbounds i16, ptr @extra, i32 %index
  %a16 = load i16, ptr %ap, align 2
  %bias = sext i16 %a16 to i32
  %s0 = add i32 %bias, %pv"""
        else:
            correction="phase[j]"
            add="%s0 = add i32 %pv, 0"
        src=src.replace("if (!(p&0x3800u)) return 0;",f"""if (!(p&0x3800u)) {{
        if (!p) return 0;
        uint32_t j={code};
        p-=(uint32_t)({correction});
        if ((p&16383u)<{width}u) return 0;
    }}""")
        ir=ir.replace("""br i1 %pass, label %accept, label %out
accept:
  %delta = lshr i32 %p, 14""",f"""br i1 %pass, label %accept, label %low
low:
  %seam = icmp eq i32 %p, 0
  br i1 %seam, label %out, label %lift
lift:
  %ph = lshr i32 %lo, 9
  {idx}
  %pp = getelementptr inbounds i16, ptr @phase, i32 %j
  %p16 = load i16, ptr %pp, align 2
  %pv = sext i16 %p16 to i32
  {add}
  %v1 = sub i32 %p, %s0
  %tail = and i32 %v1, 16383
  %unclear = icmp ult i32 %tail, {width}
  br i1 %unclear, label %out, label %accept
accept:
  %selected = phi i32 [ %p, %body ],[ %v1, %lift ]
  %delta = lshr i32 %selected, 14""")
        assert "%selected" in ir and "uint32_t j=" in src
    return src,ir


def packet():
    data=[]
    for m in MODES:
        src,_=emit(m)
        (HERE/(m+".c")).write_bytes(src.encode("ascii"))
        for key in ("cell","bank","extra","phase","step"):
            src=src.replace(key,m+"_"+key)
        data.append(src)
    data.append("uint32_t probe(uint32_t w,uint32_t m){\n"+"".join(
        f"if(m=={k})return {m}_step(w,1);\n" for k,m in enumerate(MODES))+"return 0;}\n")
    data.append("""
uint32_t close_to_ref(uint32_t w,uint32_t m){
    uint32_t x=probe(w,m);
    return x ? x : eik_exp(w);
}
uint32_t sweep(uint32_t *counts,uint32_t *first) {
    for(uint32_t w=0xbf800000u;w<0xc0800000u;++w) {
        uint32_t hot=plain_step(w,1);
        uint32_t truth=hot?hot:eik_exp(w);
        for(uint32_t m=0;m<4;++m) {
            uint32_t v=probe(w,m);
            if((v && v!=truth)||(hot && hot!=v))return w;
            uint32_t id=(m*128+((w-0xbf800000u)>>17))*4;
            id+=hot?0:v?1:2;
            counts[id]++;
            if(!first[id])first[id]=w;
        }
    }
    return 0;
}
""")
    return "\n".join(data).encode("ascii")


def store(name,rows):
    raw=gzip.compress("".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode(),mtime=0)
    (HERE/name).write_bytes(raw)
    return sha(raw)


def host():
    data=packet()
    (HERE/"harness.c").write_bytes(data)
    grid,meta=SHARED.dev()
    assert all(sha((SHARED.KIT/name).read_bytes())==d for name,d in SHARED.REF.items())
    dev=set(grid["rv32im",0])
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        so=Path(td)/("host.dll" if os.name=="nt" else "host.so")
        subprocess.run(["gcc",*SHARED.FLAGS,"-include",str(SHARED.KIT/"eik.h"),
                        str(HERE/"harness.c"),str(SHARED.KIT/"template.c"),"-o",str(so)],
                        check=True,timeout=25,cwd=td,env=dict(os.environ,TMP=td,TEMP=td,TMPDIR=td))
        lib=ct.CDLL(str(so))
        try:
            u=ct.c_uint32
            for sym,sig in [("sweep",[ct.POINTER(u)]*2),("probe",[u,u]),("close_to_ref",[u,u]),("eik_exp",[u])]:
                fun=getattr(lib,sym)
                fun.argtypes,fun.restype=sig,u
            counts=(u*2048)();first=(u*2048)()
            failure=lib.sweep(counts,first)
            assert not failure,hex(failure)
            words=dev|set(filter(None,first))
            for i in range(384):
                a,b=base(i),base(i+1)
                words.update((a-1,a,(a+b)//2,b-1,b))
            for key in D["negative_cycle_width_minus_one"]+C["odd_cycle_at_width_minus_one"]:
                words.update((key[-2][-1],key[-1][-1]))
            rows=[]
            for w in sorted(words):
                truth=lib.eik_exp(w)
                if w in dev:
                    assert all(grid[a,0][w][0]==truth for a in trial.ARCH)
                vals=[lib.probe(w,k) for k in range(4)]
                assert all(v in (0,truth) for v in vals)
                assert all(lib.close_to_ref(w,k)==truth for k in range(4))
                rows.append([w,w in dev,truth,*vals])
        finally:
            if os.name=="nt":
                import _ctypes
                _ctypes.FreeLibrary(lib._handle)
    strata={};totals={}
    for k,m in enumerate(MODES):
        strata[m]=[list(counts[(k*128+j)*4:(k*128+j)*4+3]) for j in range(128)]
        assert all(sum(a)==131072 for a in strata[m])
        totals[m]=[[sum(a) for a in zip(*strata[m][b:b+64])] for b in (0,64)]
    dump("host.json",{"modes":MODES,"strata_hot_rescue_decline":strata,"totals":totals,
         "refs":SHARED.REF,"flags":SHARED.FLAGS,"grid_sha256":meta["raw_sha256"],
         "tu":sha(data),"sample_n":len(rows),"sample_sha256":store("host.jsonl.gz",rows)})
    print(totals,len(rows))


def stage(r,k):
    if not START<=r[0]<START+N:
        return "out"
    i=(r[0]-START)>>16 if r[0]<0xc0000000 else 128+((r[0]-0xc0000000)>>15)
    return ("hot" if r[3] else "rescue" if r[3+k] else "seam" if i in (49,138,226,315) else "miss")+str(int(i>=128))


def target():
    h,isa,sources=trial.parent().helper("fused-coordinate/target.py").binding()
    raw=(HERE/"host.jsonl.gz").read_bytes()
    assert sha(raw)==json.loads((HERE/"host.json").read_bytes())["sample_sha256"]
    rows=list(map(json.loads,gzip.decompress(raw).splitlines()))
    result={}
    for a in trial.ARCH:
        call=getattr(isa,h.ARCH[a][3])
        for k,m in enumerate(MODES):
            src,ir=emit(m)
            assert (HERE/(m+".c")).read_bytes()==src.encode("ascii")
            obj,asm=h.target_obj(isa,ir,a)
            label=m+"-"+a
            (HERE/(label+".s")).write_bytes(asm.encode("ascii"))
            pc,maps,sizes,rel=isa.image(obj,"probe")
            hist=defaultdict(Counter)
            for r in rows:
                y,n=call(pc,maps,(r[0],0))
                assert y==r[3+k],(label,hex(r[0]),hex(y),hex(r[3+k]))
                hist[stage(r,k)][n]+=1
                r.append(n)
            pos=struct.unpack_from("<I",obj,32)[0]
            stride,num=struct.unpack_from("<HH",obj,46)
            sections=[struct.unpack_from("<10I",obj,pos+stride*j) for j in range(num)]
            alloc=sum(x[5] for x in sections if x[2]&2)
            result[label]={"alloc":alloc,"sections":sizes,"paths":hist,"ir":sha(ir.encode()),
                           "elf":sha(obj),"asm":sha(asm.encode()),"source":sha(src.encode())}
            print(label,alloc,{p:list(r) for p,r in hist.items()},flush=True)
    dump("target.json",{"llvm":isa.llvm.llvm_version_info,"dependencies":sources,
         "objects":result,"trace":store("trace.jsonl.gz",rows),"columns":"w dev exact, then modes for results, RV, M0+"})


if __name__=="__main__":
    if sys.argv[1:]!=["target"]:
        host()
    target()
