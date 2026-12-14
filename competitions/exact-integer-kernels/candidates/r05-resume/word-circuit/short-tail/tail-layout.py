"""All-live-call ELF proxy for the typed t_tw_low2 rewrite, with inherited refinement."""

from collections import Counter
import ctypes
import gzip
import json
import sys

import llvmlite.binding as llvm

from cert import HERE, STARTS, S, digest, rows, source
from layout import CONFIG, hist, host, isa_local, llvm_build


REFINE = """
define internal i32 @pd2(i32 %w, i32 %D, i32 %acc, i32 %e) nounwind alwaysinline {
entry:
  %frac = and i32 %w, 8388607
  %m = add i32 %frac, 8388608
  %a = lshr i32 %m, 8
  %m10 = mul i32 %m, 10
  %v = sub i32 %m10, %D
  %m8 = and i32 %m, 255
  %ma = mul i32 %a, %m8
  %ma7 = lshr i32 %ma, 7
  %aa = mul i32 %a, %a
  %h = add i32 %aa, %ma7
  %hi = lshr i32 %h, 16
  %lo = and i32 %h, 65535
  %vh = mul i32 %v, %hi
  %p = sub i32 %vh, %acc
  %early = icmp ugt i32 %e, 12
  br i1 %early, label %simple, label %fine
simple:
  %v12 = lshr i32 %v, 12
  %vl = mul i32 %v12, %lo
  %vl4 = lshr i32 %vl, 4
  %y0 = add i32 %p, %vl4
  %y = add i32 %y0, 255
  %q = lshr i32 %y, 31
  ret i32 %q
fine:
  %msq = mul i32 %m, %m
  %h0 = shl i32 %h, 16
  %rs = sub i32 %msq, %h0
  %v14 = lshr i32 %v, 14
  %rp = mul i32 %v14, %rs
  %r18 = lshr i32 %rp, 18
  %p1 = add i32 %p, %r18
  %zero = icmp eq i32 %p1, 0
  br i1 %zero, label %early0, label %long
early0:
  ret i32 0
long:
  %v16 = lshr i32 %v, 16
  %vlow = and i32 %v, 65535
  %pl0 = mul i32 %v16, %lo
  %pl1 = mul i32 %vlow, %lo
  %pl2 = lshr i32 %pl1, 16
  %pa = add i32 %p1, %pl0
  %pu = add i32 %pa, %pl2
  %h17 = lshr i32 %h, 17
  %hsq = mul i32 %h17, %h17
  %hs14 = lshr i32 %hsq, 14
  %kt = mul i32 %hs14, 19971
  %kt16 = lshr i32 %kt, 16
  %D4 = lshr i32 %D, 4
  %T0 = mul i32 %kt16, %D4
  %T = lshr i32 %T0, %e
  %last = icmp eq i32 %e, 8
  br i1 %last, label %more, label %round
more:
  %p106 = add i32 %pu, 106
  %x8 = lshr i32 %T, 8
  %xh = mul i32 %x8, %h17
  %x13 = lshr i32 %xh, 13
  %x0 = mul i32 %x13, 2353
  %x16 = lshr i32 %x0, 16
  %Tcorr = sub i32 %T, %x16
  br label %round
round:
  %B = phi i32 [%pu, %long], [%p106, %more]
  %K = phi i32 [%T, %long], [%Tcorr, %more]
  %out = add i32 %K, %B
  %res = lshr i32 %out, 31
  ret i32 %res
}
"""

ENTRY = """
entry:
  %we = lshr i32 %w, 23
  %j = and i32 %we, 3
  %qr = getelementptr inbounds [4 x [4 x i32]], ptr @rr, i32 0, i32 %j, i32 0
  %vr = getelementptr inbounds [4 x [4 x i32]], ptr @rr, i32 0, i32 %j, i32 1
  %pr = getelementptr inbounds [4 x [4 x i32]], ptr @rr, i32 0, i32 %j, i32 2
  %q = load i32, ptr %qr, align 4
  %v = load i32, ptr %vr, align 4
  %p = load i32, ptr %pr, align 4
  %f = and i32 %w, 16383
  %q16 = lshr i32 %q, 16
  %f4 = lshr i32 %f, 4
  %qf = mul i32 %q16, %f4
  %qf12 = lshr i32 %qf, 12
  %i = add i32 %qf12, %v
  %i6 = lshr i32 %i, 6
  %i6f = mul i32 %i6, %f
  %i6f10 = lshr i32 %i6f, 10
  %z = add i32 %p, %i6f10
  %z6 = lshr i32 %z, 6
  %mw = and i32 %w, 8388607
  %m = add i32 %mw, 8388608
  %m8 = shl i32 %m, 8
  %t0 = add i32 %m8, @OFFSET@
  %t = sub i32 %t0, %z6
  %bz = and i32 %w, 4286578688
  %base = sub i32 %bz, 16777216
"""

NEW = """
  %phase = and i32 %t, 127
  %pass = icmp uge i32 %phase, 6
  br i1 %pass, label %direct, label %refine
direct:
  %topq = lshr i32 %t, 7
  %yy = add i32 %base, %topq
  ret i32 %yy
refine:
  %recy = add i32 %t, 1
"""

OLD = "  %recy = add i32 %t, 0\n"

END = """
  %mu = lshr i32 %recy, 7
  %m4 = shl i32 %m, 2
  %m41 = add i32 %m4, 1
  %mu2 = shl i32 %mu, 1
  %d = sub i32 %m41, %mu2
  %D = mul i32 %d, 3
  %ws = lshr i32 %w, 22
  %wv = xor i32 %ws, -1
  %e = and i32 %wv, 30
  %act = mul i32 %D, 40960
  %acc = shl i32 %act, %e
  %inc = call i32 @pd2(i32 %w, i32 %D, i32 %acc, i32 %e)
  %b0 = add i32 %base, %mu
  %b = add i32 %b0, -1
  %out = add i32 %b, %inc
  ret i32 %out
}
"""


def ir(data):
    tab = ", ".join("[4 x i32] [" + ", ".join(f"i32 {v}" for v in r) + "]" for r in data)
    s = f"@rr = internal constant [4 x [4 x i32]] [{tab}], align 4\n" + REFINE
    for name, extra, bias in (("st_base",OLD,200), ("st_pure",NEW,199)):
        s += f"define dso_local i32 @{name}(i32 %w) nounwind {{\n"
        s += ENTRY.replace("@OFFSET@",str(bias)) + extra + END
    return s


def main():
    src = source()
    data = rows(src)
    rew = (HERE/"rewrite.inc").read_bytes()
    c = host.typed_experiment(src,rew.decode("ascii"))
    text = ir(data)
    mach = isa_local()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    out = {}
    raw = []
    with host.work_area() as (work, env):
        dll = work/("tail.dll" if sys.platform == "win32" else "tail.so")
        cpath = work/"actual.c"
        cpath.write_text(c,encoding="ascii")
        host.run([host.CC,*host.CF,*host.TRAP,"-shared",str(cpath),"-o",str(dll)],work,env)
        lib = ctypes.CDLL(str(dll))
        syms = ("st_base","st_pure")
        functions = [getattr(lib,name) for name in (*syms, "st_test_y")]
        for f in functions:
            f.argtypes, f.restype = [ctypes.c_uint32,ctypes.c_uint32],ctypes.c_uint32
        try:
            for name,(triple,cpu,features,_,kind) in CONFIG.items():
                elf, asm = llvm_build(text,triple,cpu,features)
                call = getattr(mach,kind)
                maps = [mach.image(elf,sym) for sym in syms]
                lanes = {}
                for i,(start,rs) in enumerate(zip(STARTS,data)):
                    for sign in (0,S):
                        for w in range(start,start+rs[3]):
                            w |= sign
                            vals = [call(ent,mem,w) for ent,mem,_,_ in maps]
                            ys = [f(w,i) for f in functions]
                            assert all(y == y0 for y,y0 in zip((x[0] for x in vals),ys))
                            assert vals[0][0] == vals[1][0]
                            hit = ((ys[2]-1)&127) >= 6
                            label = f"{i-7}:{'direct' if hit else 'refined'}"
                            a,b,d = lanes.setdefault(label,(Counter(),Counter(),Counter()))
                            n0,n1 = vals[0][1],vals[1][1]
                            a[n0] += 1
                            b[n1] += 1
                            d[n0-n1] += 1
                            raw.append([name,f"{w:08x}",int(hit),n0,n1])
                (HERE/f"tail-{name}.s").write_text(asm,encoding="ascii",newline="\n")
                out[name] = {"elf_sha256":digest(elf),"sections_combined_probe":maps[0][2],
                    "by_lane":{k: {"old":hist(a),"new":hist(b),"saving":hist(d)} for k,(a,b,d) in lanes.items()},
                    "mean_old":sum(n*cnt for a,_,_ in lanes.values() for n,cnt in a.items())/(len(raw)/(len(out)+1)),
                    "mean_new":sum(n*cnt for _,b,_ in lanes.values() for n,cnt in b.items())/(len(raw)/(len(out)+1)),
                }
        finally:
            if sys.platform == "win32":
                import _ctypes
                _ctypes.FreeLibrary(lib._handle)
    r = b"".join(json.dumps(d,separators=(",",":")).encode("ascii")+b"\n" for d in raw)
    (HERE/"tail-trace.jsonl.gz").write_bytes(gzip.compress(r,mtime=0))
    doc = {
        "seed":None,"llvm":llvm.llvm_version_info,"scope":
            "companion IR, inlined t_pd2, typed four-row local lookup; no original whole caller "
            "or pinned Clang C frontend",
        "rewrite_sha256":digest(rew),"ir_sha256":digest(text.encode("ascii")),
        "uncompressed_trace_sha256":digest(r),"calls_per_target":len(raw)//2,
        "targets":out,
    }
    (HERE/"tail-layout.json").write_text(json.dumps(doc,indent=2)+"\n",encoding="ascii",newline="\n")
    for name, v in out.items():
        print(name, v["mean_old"], v["mean_new"])


if __name__ == "__main__":
    main()
