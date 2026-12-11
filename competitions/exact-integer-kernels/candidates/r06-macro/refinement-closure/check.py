"""Strict native C, independent exact-c, and companion LLVM target handoff trace."""
import ctypes as ct
from contextlib import ExitStack
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import cache
import gzip
import json
import math
import platform
from pathlib import Path
import os
import re
import struct
import subprocess as sp
import sys
import time
from tempfile import TemporaryDirectory
import types

from budget import tools, HERE, ARCH, FN

SIGN, MASK, INF = 1<<31, (1<<32)-1, 0x7f800000
H, Q = 1<<23, 1<<47
IR_LEAF = """
  %man = and i32 %lo, 8388607
  %is_normal = icmp uge i32 %lo, 8388608
  %hidden = select i1 %is_normal, i32 8388608, i32 0
  %full = add i32 %man, %hidden
  %twice = shl i32 %full, 1
  %m = or i32 %twice, 1
  %dl = and i32 %meta, 65535
  %er = lshr i32 %meta, 16
  %mh = lshr i32 %m, 16
  %ml = and i32 %m, 65535
  %z0 = mul i32 %m, %dh
  %z1 = mul i32 %mh, %dl
  %z2 = mul i32 %ml, %dl
  %z3 = lshr i32 %z2, 16
  %z4 = add i32 %z0, %z1
  %folded = add i32 %z4, %z3
  %n8 = shl i32 %nl, 8
  %z = sub i32 %n8, %folded
  %zl = sub i32 %z, %er
  %zlstrict = sub i32 %zl, 1
  %zh = add i32 %z, %er
  %ls = lshr i32 %zlstrict, 31
  %hs = lshr i32 %zh, 31
  %bad = icmp ne i32 %ls, %hs
  %inc = xor i32 %hs, 1
  %out = add i32 %lo, %inc
  %yes = select i1 %bad, i32 -1, i32 %out
"""
IR = "define i32 @rc_regs(i32 %lo,i32 %nl,i32 %dh,i32 %meta) {\nentry:\n"+IR_LEAF+"""
  ret i32 %yes
}
define i32 @rc_entry(ptr %p) {
entry:
  %lo = load i32, ptr %p, align 4
  %m_p = getelementptr inbounds i32, ptr %p, i32 4
  %mode = load i32, ptr %m_p, align 4
  %hot_bit = and i32 %mode, 1
  %hot = icmp ne i32 %hot_bit, 0
  br i1 %hot, label %pack, label %refine
refine:
  %p1 = getelementptr inbounds i32, ptr %p, i32 1
  %p2 = getelementptr inbounds i32, ptr %p, i32 2
  %p3 = getelementptr inbounds i32, ptr %p, i32 3
  %nl = load i32, ptr %p1, align 4
  %dh = load i32, ptr %p2, align 4
  %meta = load i32, ptr %p3, align 4
"""+IR_LEAF+"""
  br label %pack
pack:
  %v = phi i32 [%lo,%entry], [%yes,%refine]
  %sign = and i32 %mode, -2147483648
  %return = or i32 %v, %sign
  ret i32 %return
}
"""


def sha(b): return tools.sha(b)
def hx(n): return f"{n:08x}"


def gnum(w):
    e=(w>>23)&255
    m=(w&0x007fffff) | (H if e else 0)
    return F(m)*tools.scale(max(e,1)-150)


def floorword(v):
    assert 0<=v<1
    if v<tools.scale(-126):
        return v*tools.scale(149)//1
    e=tools.binade(v)
    return ((e+126)<<23)+(v*tools.scale(23-e)//1)


@cache
def factor(w, kind):
    mag = w & (SIGN-1)
    y = gnum(mag)*(1+kind)
    with localcontext(prec=80):
        x=Decimal(y.numerator)/Decimal(y.denominator)
        assert F(x)==y
        x=(-x).exp()
        return F(x.next_minus()), F(x.next_plus())


def make_packet(lo, normN, D, mode):
    n=round((normN[0]+normN[1])*Q/2)
    d=round((D[0]+D[1])*Q/2)
    error=256*math.ceil(tools.maxerr(normN,F(n,Q))*Q)
    error+=512*math.ceil(tools.maxerr(D,F(d,Q))*Q)+1
    assert 0<=error<65536 and 0<d<=Q
    # D may equal the inclusive limit Q exactly (normalized den=1).
    assert d>>16<=0x80000000
    return (lo,n&MASK,d>>16,(error<<16)|(d&65535),mode)


def from_word(w, kind):
    mag=w&(SIGN-1)
    if not 0x30800000<=mag<0x43000000:
        return None
    sign=w&SIGN
    p=factor(mag,kind)
    D=tuple((1+x)/2 for x in p)
    N=(tuple((1-x)/2 for x in p[::-1]) if kind else
       tuple(x/2 for x in p) if sign else (F(1,2), F(1,2)))
    vb=tuple(sorted(n/d for n,d in zip(N,D[::-1] if (kind or not sign) else D)))
    lo=floorword(vb[0])
    dy=gnum(lo+1)-gnum(lo)
    mid=gnum(lo)+dy/2
    if not (mid-dy/4<=vb[0]<=vb[1]<=mid+dy/4):
        return None
    e=max(lo>>23,1)-127
    return make_packet(lo,tuple(n*tools.scale(-e) for n in N),D,sign if kind else 0)


def artificial():
    for lo in (0,1,0x00012345,0x007fffff,0x00800000,0x3e7fffff,0x3f7fffff):
        step=gnum(lo+1)-gnum(lo)
        e=max(lo>>23,1)-127
        for d in (F(1,2), F(7,8), F(Q-1,Q), F(1)):
            for off in (F(-1,4), -tools.scale(-18), -tools.scale(-35), F(0),
                        tools.scale(-35), tools.scale(-18), F(1,4)):
                t=(gnum(lo)+(F(1,2)+off)*step)*d*tools.scale(-e)
                p=make_packet(lo,(t,t),(d,d),0)
                ref=lo+int(off>0 or (off==0 and lo&1))
                yield p,ref,"synthetic_phase"
    # Explicit hot pass-through; not an input-word accelerator.
    for lo, sign in ((0x00800000,0),(0x3f000000,SIGN)):
        yield (lo,0,0,0,1|sign),lo|sign,"hot"


def audit_template(c):
    t=(tools.RUNTIME/"template.c").read_bytes()
    assert sha(t)==tools.HASH["template.c"]
    s=t.decode("utf-8")
    # Fallback by formal interface, not a graft to #50. Official exp untouched.
    for fn in FN:
        old=f"static bool fast_{fn}(uint32_t x, uint32_t *out)\n{{\n    (void)x;\n    (void)out;\n    return false;\n}}"
        new=f"static bool fast_{fn}(uint32_t x, uint32_t *out)\n{{\n    *out=rc_{fn}(x);\n    return *out != RC_DEFERS;\n}}"
        assert s.count(old)==1
        s=s.replace(old,new)
    c=re.sub(r"(?m)^uint32_t rc_(sigmoid|tanh)\(",r"static uint32_t rc_\1(",c)
    return (c+"\n"+s).encode("utf-8")


def interpreter():
    s=tools.TRACE.read_text(encoding="utf-8")
    changes={
        "r[1], r[2], r[10] = STOP, STACK, word":
          "r[1], r[2] = STOP, STACK\n    r[10:14] = word if isinstance(word,tuple) else (word,0,0,0)",
        "r[0], r[13], r[14] = word, STACK, STOP | 1":
          "r[13], r[14] = STACK, STOP | 1\n    r[0:4] = word if isinstance(word,tuple) else (word,0,0,0)",
        "        elif h & 0xf800 == 0x4800:":"""        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            b = (16, 8, 16, 8)[k]
            u = r[rs] & ((1 << b) - 1)
            r[rd] = (signed(u,b) & MASK) if k < 2 else u
        elif h & 0xf000 == 0xc000:
            base = (h >> 8) & 7
            which = [i for i in range(8) if h & (1<<i)]
            assert h & 0x800 and which
            start = r[base]
            for j,i in enumerate(which):
                r[i] = mem.read(start+4*j,4)
            if base not in which:
                r[base] = (start+4*len(which)) & MASK
        elif h & 0xf800 == 0x4800:""",
    }
    for a,b in changes.items():
        assert s.count(a)==1
        s=s.replace(a,b)
    # Do not shadow the function's entry address while decoding LDMIA.
    s=s.replace("start = r[base]\n", "base_addr = r[base]\n").replace("mem.read(start+4*j,4)","mem.read(base_addr+4*j,4)").replace("(start+4*len(which))","(base_addr+4*len(which))")
    m=types.ModuleType("rc_trace")
    exec(compile(s,str(tools.TRACE),"exec"),m.__dict__)
    m.llvm.initialize_all_targets()
    m.llvm.initialize_all_asmprinters()
    return m


def target_trace(packets):
    m=interpreter()
    result, logs = {}, []
    for a in ARCH:
        obj,asm=tools.target_obj(m,IR,a)
        bs=asm.encode("ascii")
        (HERE/f"residue-{a}.s").write_bytes(bs)
        costs={}
        for fn in ("rc_regs","rc_entry"):
            pc, initial, sz, reloc=m.image(obj,fn)
            run=getattr(m,tools.ARCH[a][3])
            hs={}
            for i,(lane,w,pack,want,expected_kind) in enumerate(packets):
                hot=bool(pack[4]&1)
                if fn=="rc_regs" and hot: continue
                maps=initial.copy()
                if fn=="rc_entry":
                    arg=0x70000
                    maps[arg]=struct.pack("<5I",*pack)
                else:
                    arg=tuple(pack[:4])
                out,count=run(pc,maps,arg)
                if fn=="rc_regs" and out!=MASK: out|=pack[4]&SIGN
                assert out==want,(a,fn,lane,hx(w),pack,hx(out),hx(want))
                key="hot" if hot else "defer" if out==MASK else "commit"
                hs.setdefault(key,Counter())[count]+=1
                logs.append([a,fn,i,key,count])
            costs[fn]={g:tools.slim_hist(c) for g,c in hs.items()}
        result[a]={"elf_sha256":sha(obj),"assembly_sha256":sha(bs),
                   "sections":sz,"relocations":reloc,"trace":costs}
    return result, logs, m.llvm.llvm_version_info


def dump(name,rows):
    raw=b"".join(json.dumps(r,separators=(",",":")).encode()+b"\n" for r in rows)
    g=gzip.compress(raw,mtime=0)
    (HERE/f"{name}.jsonl.gz").write_bytes(g)
    return {"n":len(rows),"raw_sha256":sha(raw),"gzip_sha256":sha(g)}


def cayley_grid():
    # A deterministic all-exponent grid plus body, seams, subnormal/zero
    # output transitions, NaN and overflow-directed neighborhoods.
    a={(((e<<23)|(i<<20)|((e*131143+i*7919)&0xfffff)) | s<<31)
       for e in range(256) for i in range(8) for s in (0,1)}
    for j in range(3072):
        w=0x3e000000+j*16384+((j*977+503)&16383)
        a.update((w,w|SIGN))
    for w in (0,0x007fffff,0x30800000,0x41800000,0x43000000,
              0x42aeac4f,0x42cff1b5,0x7f800000,0x7fc00000,0x7fffffff):
        for d in range(-4,5):
            if 0<=w+d<SIGN: a.update((w+d,(w+d)|SIGN))
    return sorted(a)


def model_counts(kind,w):
    mag=w&(SIGN-1)
    if mag<0x30800000 or mag>=0x43000000: return None
    n=max(0,(mag>>23)+kind-123)
    p=4 if mag<0x41800000 else 12
    d=10 if p==4 else 26
    return {"p":p,"doublings":n,"series_and_squares":2*(d+n),
            "literal_schoolbook_16x16_products":2*(d+n)*(p+1)**2,
            "restoring_division_rounds_before_final_output":2*16*p}


def main():
    start=tools.stamp(); t0=time.perf_counter()
    for f in ("eik.h","template.c"):
        assert sha((tools.RUNTIME/f).read_bytes())==tools.HASH[f]
    source=(HERE/"cayley.c").read_text("ascii")
    srcfull=audit_template(source)
    results, cayley_logs, packets = {}, [], []
    grid=cayley_grid()
    with TemporaryDirectory(prefix=".rc-verify-",dir=HERE) as tmp, ExitStack() as stack:
        work=Path(tmp)
        fused=work/"cayley-adapter.c"; fused.write_bytes(srcfull)
        for name, path in (("exact",tools.RUNTIME/"template.c"),("cayley",HERE/"cayley.c"),
                           ("residue",HERE/"residue.c"),("cayley_fallback",fused)):
            obj=tools.compile_dll(work,path,name,sanitize=(name!="exact"))
            results[name]=obj; stack.callback(tools.release,obj)
        exact, ca, rr=[results[n] for n in ("exact","cayley","residue")]
        regs=rr.rc_regs; regs.argtypes=[ct.c_uint32]*4; regs.restype=ct.c_uint32
        entry=rr.rc_entry; entry.argtypes=[ct.POINTER(ct.c_uint32)]; entry.restype=ct.c_uint32
        ca_summary={}
        packet_summary={}
        for k,fn in enumerate(FN):
            cref=tools.unary(exact,"eik_"+fn)
            new=tools.unary(ca,"rc_"+fn)
            adapter=tools.unary(results["cayley_fallback"],"eik_"+fn)
            cres, pres = Counter(), Counter()
            direct = []
            for w in grid:
                want=cref(w)
                got=new(w)
                assert got in (want, INF),("cayley",fn,hx(w),hx(got),hx(want))
                assert adapter(w)==want
                cres["certified" if got!=INF else "defer"]+=1
                if got==INF: direct.append(hx(w))
                cayley_logs.append([fn,hx(w),hx(want),hx(got)])
                p=from_word(w,k)
                if p is None: continue
                reg=regs(*p[:4])
                v=entry((ct.c_uint32*5)(*p))
                assert v == (reg|(p[4]&SIGN))
                assert v in (want,MASK),(fn,hx(w),p,hx(v),hx(want))
                g="defer" if v==MASK else "commit"
                packets.append((fn,w,p,v,"analytic"))
                pres[g]+=1
            ca_summary[fn]={"words":len(grid),"counts":cres,"first_defers":direct[:12]}
            packet_summary[fn]=pres
        artificial_summary=Counter()
        for p, ans, name in artificial():
            v=entry((ct.c_uint32*5)(*p))
            assert v in (ans,MASK),(p,hx(ans),hx(v))
            packets.append((name,0,p,v,name))
            artificial_summary["hot" if name=="hot" else "defer" if v==MASK else "commit"]+=1
        # A deliberate cross-wrap check outside the small-distance contract.
        lo=0x3f123456; d=F(7,8); step=gnum(lo+1)-gnum(lo)
        incorrectly_far=gnum(lo)+F(7,2)*step
        t=d*incorrectly_far*2
        bad=make_packet(lo,(t,t),(d,d),0)
        v=entry((ct.c_uint32*5)(*bad))
        assert v!=floorword(incorrectly_far)+1
        illegal={"why":"true output 3.0 ulps above retained midpoint; ABI contract intentionally broken",
                 "words":[hx(x) for x in bad],"correct_if_decoded_full":hx(floorword(incorrectly_far)+1),
                 "incorrect_detached":hx(v)}
        packets.append(("contract_violation",0,bad,v,"failed_precondition"))
    arch, tr, llvm=target_trace(packets)
    hist={"cayley":dump("cayley-differential",cayley_logs),
          "packets":dump("residue-packets",[[a,hx(w),*p,hx(v),n] for a,w,p,v,n in packets]),
          "trace":dump("residue-isa",tr)}
    rec={"start":start,"end":tools.stamp(),"elapsed_s":time.perf_counter()-t0,"seed":None,
         "env":{"cpu":os.getenv("PROCESSOR_IDENTIFIER"),"platform":platform.platform(),
                "python":sys.version,"gcc":sp.check_output([os.environ.get("CC","gcc"),"--version"],text=True).splitlines()[0],
                "llvm":llvm},
         "sources":{"script_sha256":sha(Path(__file__).read_bytes()),"residue_sha256":sha((HERE/"residue.c").read_bytes()),
                    "cayley_sha256":sha((HERE/"cayley.c").read_bytes()),"cayley_adapter_sha256":sha(srcfull),
                    "cayley_adapter_bytes":len(srcfull),"companion_IR_sha256":sha(IR.encode("ascii")),
                    "template_sha256":tools.HASH["template.c"],"header_sha256":tools.HASH["eik.h"],
                    "leaf_ISA_base_sha256":sha(tools.TRACE.read_bytes())},
         "cayley_differential":ca_summary,"packet_differential":packet_summary,"artificial":artificial_summary,
         "invalid_envelope_witness":illegal,"target_handoff":arch,"records":hist,
         "cayley_source_schedule_diagnostic_only":{
             k:{hx(w):model_counts(i,w) for w in (0x3f000000,0x3f800000,0x40000000,0x41800000,0xc2c00000)}
             for i,k in enumerate(FN)},
         "scope":"two integer C probes GCC strict and UBSan trap. Exact-c not input generation. "
                 "LLVM companion replays real packet entry including branch/load/sign/return. "
                 "Analytic packet producer and Cayley object not timed as actual target functions; "
                 "no scoring/hard/confirm/official static or fullcheck."}
    (HERE/"check-receipt.json").write_bytes((json.dumps(rec,indent=2)+"\n").encode("ascii"))
    print(json.dumps({k:rec[k] for k in ("cayley_differential","packet_differential","artificial",
                                          "invalid_envelope_witness","target_handoff")},indent=2))


if __name__=="__main__":
    main()
