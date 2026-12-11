"""Seedless wide signed rank / normalized tangent-flow probes (Windows C11 + LLVM ISA).

Run `python -B forward.py` here. All generated files and compiler temporaries
are written below this directory. Neither input is fitted to oracle outputs.
"""

import argparse
from collections import Counter
from contextlib import ExitStack
import ctypes as ct
from decimal import Decimal, Inexact, localcontext
from fractions import Fraction as F
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
import time
import types

HERE = Path(__file__).resolve().parent
CAND = HERE.parents[1]
ROOT = HERE.parents[4]
R05 = CAND / "r05-resume"
RUNTIME = ROOT / ".runtime/eik-r01"
HISTORY = (R05 / "measurement/run-48755072668/eik-r03-90m-48755072668"
           / "r05-public-portfolio.jsonl.gz")
TRACE = R05 / "quotient-map/trace.py"
HASH = {
    "eik.h": "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca",
    "template.c": "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
    "history": "fb1f8c067fe333b8491d405648b77730a0cd67fd5aaa52cfb9fd280520654b3d",
    "#50": "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3",
}
ARCH = {
    "rv32im": ("riscv32-unknown-elf", "generic-rv32", "+m,-c", "rv32"),
    "thumbv6m": ("thumbv6m-none-eabi", "cortex-m0plus", "", "thumb"),
}
FN = ("sigmoid", "tanh")
MASK = (1 << 32) - 1
SIGN = 1 << 31
MANT = 1 << 23
P = 32
SIG = 0x3f000000
TAN = 0x3d800000
LO, HI = 0x3e000000, 0x41000000  # [.125,8) in each original input
SHAPES = {"rank": (15, 17, 2), "flow": (16, 16, 3)}


def sha(x):
    return hashlib.sha256(x).hexdigest()


def stamp():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def hx(x):
    return f"{x:08x}"


def scale(e):
    return F(2)**e


def xrat(w):
    return (MANT + (w % MANT)) * scale((w >> 23) - 150)


def t_bounds(y):
    # y is an exact dyadic. Decimal.exp is correctly rounded, and adjacent
    # representables enclose it; division below is exact rational arithmetic.
    with localcontext(prec=60) as ctx:
        dy = Decimal(y.numerator) / Decimal(y.denominator)
        assert F(dy) == y and not ctx.flags[Inexact]
        p = (-dy).exp()
        l, h = F(p.next_minus()), F(p.next_plus())
    return (1-h)/(1+h), (1-l)/(1+l)


def raw_pair(t, lane):
    a, b = t
    return ((1+a)/2, (1+b)/2) if lane == 0 else ((1-b)/2, (1-a)/2) if lane == 1 else t


def binade(x):
    e = x.numerator.bit_length() - x.denominator.bit_length()
    return e - (x < scale(e))


def coord(t, lane, e):
    raw = tuple(((e+127)<<23) - MANT + x*scale(23-e) for x in raw_pair(t, lane))
    if lane == 1:
        return SIG-raw[1], SIG-raw[0]
    b = SIG if lane == 0 else TAN
    return raw[0]-b, raw[1]-b


def qround(bounds, q):
    # A tie is not needed: these are approximation coefficients, not answers.
    l, h = (round(v*q) for v in bounds)
    assert l == h
    return l


def maxerr(bounds, v):
    return max(abs(bounds[0]-v), abs(bounds[1]-v))


def make(shape):
    bits, aq, fields = SHAPES[shape]
    step, half = 1<<bits, 1<<(bits-1)
    size = (HI-LO)>>bits
    # Memoize shared analytic T(y) samples between the sigmoid signs and
    # across compatible input binades of T(2*x). No reference outputs here.
    shared = {}
    table, upper, status, stat = [], [], [], {}
    residue_spans = []
    for lane in range(3):
        for i in range(size):
            wa = LO + i*step
            dy = xrat(wa+1)-xrat(wa)
            y0 = xrat(wa)
            if lane == 2:
                dy *= 2
                y0 *= 2
            yh = dy*half
            iv = []
            for y in (y0, y0+yh, y0+2*yh):
                if y not in shared:
                    shared[y] = t_bounds(y)
                iv.append(shared[y])
            (tl, _), (cl, ch), (_, th) = iv
            qmin = min(raw_pair(t, lane)[0] for t in (iv[0], iv[2]))
            qmax = max(raw_pair(t, lane)[1] for t in (iv[0], iv[2]))
            reason, U, W = "seam", 0, P
            B = A = K = 0
            if binade(qmin) == binade(qmax):
                e = binade(qmin)
                s = scale(23-e-(lane != 2))  # rank derivative w.r.t. T
                a, c, b = [coord(t, lane, e) for t in iv]
                if shape == "rank":
                    sl = ((b[0]-a[1])/step, (b[1]-a[0])/step)
                    base = ((a[0]+b[0])/2, (a[1]+b[1])/2)
                    A = qround(sl, 1<<aq)
                    err = (half*maxerr(sl, F(A,1<<aq)) + F(1,P))  # both RNs
                    sag = s*th*(1-tl*tl)/2 * (2*yh)**2/8
                    U, L = math.ceil(P*(err+sag)), -math.ceil(P*err)
                    lb = max(F(0), (2*c[0]-a[1]-b[1])/4)
                    if lb > F(1,2):
                        residue_spans.append((lane, wa, lb))
                else:
                    base = c
                    dx = (s*(1-ch*ch)/2, s*(1-cl*cl)/2)
                    sl = tuple(d*dy for d in dx)
                    A = qround(sl, 1<<aq)
                    factor = (cl*dy/2, ch*dy/2)
                    K = qround(factor, 1<<36)
                    p = yh/2
                    assert p < 1
                    # Hyperbolic addition: two residuals oppose each other.
                    approx = dx[1]*yh**3*max(1/(12*(1-p)**2), (ch/2)**2/(1-p))
                    ea = half*maxerr(sl, F(A,1<<aq)) + F(1,2*P)
                    ek = half*maxerr(factor, F(K,1<<36)) + scale(-18)
                    vmax = F(A*half,1<<aq)+F(1,2*P)
                    err = approx + ea*(1+p) + vmax*ek + F(1,P)
                    U = math.ceil(P*err)
                    L = -U
                W = U-L
                B = qround(tuple(t+F(1,2) for t in base), P) + U
                if shape == "rank":
                    dmax = math.ceil(F(A*half*P,1<<aq)+F(1,2))
                    km = cm = 0
                else:
                    dmax = math.ceil(F(A*half*P,1<<aq)+F(1,2))
                    km = math.ceil(F(K*half,1<<19)+F(1,2))
                    cm = math.ceil(F(dmax*km,1<<17)+F(1,2))
                if A >= 1<<23 or A*half+(1<<(aq-6)) >= SIGN or \
                   K*half+(1<<18) >= SIGN or km*dmax+(1<<16) >= SIGN or \
                   not (0 < B-dmax-cm and B+dmax+cm <= MASK):
                    reason = "headroom"
                elif W >= P-1:
                    reason = "phase_width"
                else:
                    reason = "active"
            stat.setdefault(f"{lane}/{(wa>>23)-127}", Counter())[reason] += 1
            status.append(reason)
            upper.append(U)
            table.append((B, A | (W<<23), K)[:fields] if reason == "active"
                         else (0, P<<23, 0)[:fields])
    return table, upper, status, {
        "row_census_by_lane_exponent": stat,
        "t_points": len(shared),
        "rank_rows_proved_no_uniform_radius_half": len(residue_spans),
        "rank_radius_lower_bound_first": [
            {"lane": lane, "left_word": hx(wa), "lower_ulp_decimal": float(lb)}
            for lane, wa, lb in residue_spans[:4]
        ],
    }


class Kernel:
    """Emit defined unsigned C and matching IR from the same compact ops."""

    def __init__(self, shape, fn):
        k, aq, self.fields = SHAPES[shape]
        self.name = f"{shape}_{fn}"
        self.ops = []
        f = self.op
        f("mag", "and", "w", SIGN-1)
        f("off", "sub", "mag", LO)
        f("outside", "uge", "off", HI-LO)
        f(None, "guard", "outside")
        f("j0", "lshr", "off", k)
        if fn == "sigmoid":
            f("sgn", "lshr", "w", 31)
            f("bias", "mul", "sgn", (HI-LO)>>k)
        f("j", "add", "j0", "bias" if fn == "sigmoid" else 2*((HI-LO)>>k))
        for j, n in enumerate(("b", "aw", "c")[:self.fields]):
            f(n, "load", "j", j)
        f("a", "and", "aw", (1<<23)-1)
        f("lim", "lshr", "aw", 23)
        f("low", "and", "off", (1<<k)-1)
        f("r", "sub", "low", 1<<(k-1))
        self.mulround("d", "a", "r", aq-5)
        if shape == "flow":
            self.mulround("k", "c", "r", 19)
            self.mulround("corr", "k", "d", 17)
            f("v", "sub", "d", "corr")
        f("z", "add", "b", "v" if shape == "flow" else "d")
        f("rem", "and", "z", P-1)
        f("uncertain", "ule", "rem", "lim")
        f(None, "guard", "uncertain")
        f("q", "lshr", "z", 5)
        if fn == "sigmoid":
            f("mask", "sub", 0, "sgn")
            f("flip", "xor", "q", "mask")
            f("dsgn", "sub", "flip", "mask")
            f("out", "add", "dsgn", SIG)
        else:
            f("base", "add", "q", TAN)
            f("signedbit", "and", "w", SIGN)
            f("out", "or", "base", "signedbit")

    def op(self, n, op, a, b=None):
        self.ops.append((n, op, a, b))

    def mulround(self, n, a, b, s):
        self.op(n+"_prod", "mul", a, b)
        self.op(n+"_bias", "add", n+"_prod", 1<<(s-1))
        self.op(n, "asr", n+"_bias", s)

    def c(self, storage=""):
        syms = {"add": "+", "sub": "-", "and": "&", "mul": "*", "lshr": ">>",
                "xor": "^", "or": "|", "uge": ">=", "ule": "<="}
        def v(a):
            return f"{a}u" if isinstance(a,int) else a
        out = [f"{storage}uint32_t {self.name}(uint32_t w) {{"]
        for n, op, a, b in self.ops:
            if op == "guard":
                out.append(f"    if ({a}) return 0u;")
            elif op == "load":
                out.append(f"    uint32_t {n} = rows[{a}][{b}];")
            elif op == "asr":
                out.append(f"    uint32_t {n} = (({a} ^ {SIGN}u) >> {b}) - {SIGN>>b}u;")
            else:
                out.append(f"    uint32_t {n} = {v(a)} {syms[op]} {v(b)};")
        return "\n".join(out + ["    return out;", "}", ""])

    def ir(self, dims):
        def v(a):
            return str(a) if isinstance(a,int) else "%"+a
        out = [f"define dso_local i32 @{self.name}(i32 %w) {{", "entry:"]
        for n, op, a, b in self.ops:
            if op == "guard":
                out.extend([f"  br i1 %{a}, label %miss, label %{a}_no", f"{a}_no:"])
            elif op == "load":
                out += [f"  %{n}_ptr = getelementptr inbounds {dims}, ptr @rows, i32 0, i32 %{a}, i32 {b}",
                        f"  %{n} = load i32, ptr %{n}_ptr, align 4"]
            else:
                cmd = "icmp "+op if op in ("uge","ule") else "ashr" if op == "asr" else op
                out.append(f"  %{n} = {cmd} i32 {v(a)}, {v(b)}")
        return "\n".join(out + ["  ret i32 %out", "miss:", "  ret i32 0", "}", ""])


def emit(shape, table, storage=""):
    progs = [Kernel(shape, fn) for fn in FN]
    r, f = len(table), progs[0].fields
    dims, rowtype = f"[{r} x [{f} x i32]]", f"[{f} x i32]"
    c = f"static const uint32_t rows[{r}][{f}] = {{\n"
    c += "\n".join("    {"+", ".join(f"{x}u" for x in row)+"}," for row in table)
    c += "\n};\n\n" + "\n".join(p.c(storage) for p in progs)
    ir = f"@rows = internal unnamed_addr constant {dims} [\n"
    ir += ",\n".join(rowtype+" ["+", ".join(f"i32 {x}" for x in row)+"]" for row in table)
    ir += "\n], align 4\n\n" + "\n".join(p.ir(dims) for p in progs)
    return c, ir


def idx(shape, fn, w):
    off = (w&(SIGN-1))-LO
    if not 0 <= off < HI-LO:
        return None
    k = SHAPES[shape][0]
    lane = w>>31 if fn == "sigmoid" else 2
    return (lane*((HI-LO)>>k)+(off>>k), (off&((1<<k)-1))-(1<<(k-1)))


def model(shape, fn, w, tab, up):
    pos = idx(shape, fn, w)
    if pos is None:
        return 0, None, 0
    j, r = pos
    _, aq, _ = SHAPES[shape]
    B, AW, *K = tab[j]
    A, W = AW&((1<<23)-1), AW>>23
    if W == P:
        return 0, None, 0
    def rnd(p, s):
        return (p + (1<<(s-1))) >> s
    d = rnd(A*r, aq-5)
    z = B+d-(rnd(rnd(K[0]*r,19)*d,17) if K else 0)
    def unpack(q):
        if fn == "tanh":
            return (w&SIGN)|(TAN+q)
        return SIG + (-q if w&SIGN else q)
    return (unpack(z>>5) if z%P>W else 0, unpack((z-up[j])>>5), z%P)


def weight(w):
    e = (w>>23)&255
    n = 64 if 96<=e<=134 else 4
    t = 0.
    if 1 <= e <= 254:
        k = (w&(MANT-1))//(MANT//n)
        a = math.ldexp(1.,e-127)/math.sqrt(2)
        t = sum(q*.5*(math.erfc((a/s)*(1+k/n))-math.erfc((a/s)*(1+(k+1)/n)))
                for q,s in ((.8,3),(.2,1)))
    return (t, 1/(78*n) if 96<=e<=134 else 0., 1/(512*n))


def history():
    raw = HISTORY.read_bytes()
    assert sha(raw) == HASH["history"]
    meta = json.loads(HISTORY.with_suffix("").with_suffix(".json").read_bytes())
    assert meta["source_sha256"]["50"] == HASH["#50"]
    out = {(a,f): {} for a in ARCH for f in FN}
    for row in gzip.decompress(raw).splitlines():
        a, f, w, v, costs = json.loads(row)
        if f in FN:
            out[a,f][int(w,16)] = int(v,16), costs["50"]
    for (a,f), d in out.items():
        assert len(d) == 6728
        expected = meta["targets"][a]["lanes"][f]["per_source"]["50"]
        for k, n in enumerate(expected):
            assert abs(n-sum(c*weight(w)[k] for w,(_,c) in d.items())) < 1e-10
    assert all(out["rv32im", f].keys() == out["thumbv6m", f].keys() for f in FN)
    return out


def extras(shape):
    step = 1<<SHAPES[shape][0]
    n = (HI-LO)//step
    words = {f: {0, SIGN, 1, SIGN+1, 0x7f800000,0xff800000,
                 0x7f800001,0xff800001,0x7fffffff,0xffffffff} for f in FN}
    for j in range(n):
        a = LO+step*j
        for s in (0,SIGN):
            # Every cell, including seam/headroom/phase rejects, has a center
            # and at least two directed words. No scoring pool is read.
            for off in (0, step//2, step-1):
                for fn in FN:
                    words[fn].add(s|(a+off))
        if j%16 == 0:
            for f in FN:
                for s in (0,SIGN):
                    words[f].add(s|(a-1))
    for s in (0,SIGN):
        for f in FN:
            words[f].update(s|w for w in (LO-1, LO, HI-1, HI, HI+1))
    return words


def compile_dll(work, src, name, sanitize=False):
    gcc = os.environ.get("CC","gcc")
    dll = work/(name+(".dll" if os.name=="nt" else ".so"))
    flags = ["-Wall","-Wextra","-Werror","-pedantic-errors"] if name != "exact" else []
    if name.endswith("_fallback"):
        # GCC's maybe-uninitialized warning in the byte-identical exact-c
        # bf_add under UBSan is diagnostic only; do not edit official code.
        flags += ["-Wno-error=maybe-uninitialized"]
    if sanitize:
        flags += ["-fsanitize=undefined", "-fsanitize-undefined-trap-on-error"]
    sp.run([gcc,"-std=c11","-O2","-ffreestanding","-fno-builtin",*flags,"-shared",
            *(["-static-libgcc"] if os.name=="nt" else ["-fPIC"]),
            "-include",str(RUNTIME/"eik.h"),str(src),"-o",str(dll)], check=True,
           cwd=work, env={**os.environ,**dict.fromkeys(("TMP","TEMP","TMPDIR"),str(work))})
    return ct.CDLL(str(dll))


def unary(lib, sym):
    fn = getattr(lib,sym)
    fn.argtypes = [ct.c_uint32]
    fn.restype = ct.c_uint32
    return fn


def release(lib):
    import _ctypes
    (_ctypes.FreeLibrary if os.name == "nt" else _ctypes.dlclose)(lib._handle)


def load_isa():
    # Runtime-only extension for Thumb SXTH/SXTB/UXTH/UXTB, which do not set
    # NZCV. The historical interpreter stays byte-identical.
    source = TRACE.read_text(encoding="utf-8")
    at = "        elif h & 0xf800 == 0x4800:"
    extend = """        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            b = (16, 8, 16, 8)[k]
            u = r[rs] & ((1 << b) - 1)
            r[rd] = (signed(u, b) & MASK) if k < 2 else u
"""
    assert source.count(at)==1
    m = types.ModuleType("sf_trace")
    exec(compile(source.replace(at, extend+at), str(TRACE), "exec"), m.__dict__)
    m.llvm.initialize_all_targets()
    m.llvm.initialize_all_asmprinters()
    return m


def target_obj(m, text, a):
    tr, cpu, feats, _ = ARCH[a]
    tm = m.llvm.Target.from_triple(tr).create_target_machine(cpu=cpu, features=feats, opt=2,
                                                              reloc="static", codemodel="small")
    mod = m.llvm.parse_assembly(text)
    mod.triple, mod.data_layout = tr, str(tm.target_data)
    mod.verify()
    pb = m.llvm.create_pass_builder(tm,m.llvm.create_pipeline_tuning_options(speed_level=2))
    pb.getModulePassManager().run(mod,pb)
    return tm.emit_object(mod), tm.emit_assembly(mod)


def slim_hist(c):
    n = sum(c.values())
    return {"n":n,"min":min(c) if n else None,"max":max(c) if n else None,
            "mean":sum(k*v for k,v in c.items())/n if n else None,
            "hist":dict(sorted(c.items()))}


def cost_proxy(h, by_arch):
    weights = (.55,.30,.05)
    groups, logs = {}, [0.,0.,0.]
    for (a,fn), d in h.items():
        B, O, F, U = ([0.]*3 for _ in range(4))
        cov, avail = [0.]*3, [0.]*3
        hypothetical = min((n for v,n in by_arch[a,fn].values() if v), default=1)
        for w,(old, p) in d.items():
            hit, n = by_arch[a,fn][w]
            for j, wt in enumerate(weight(w)):
                B[j] += wt*p
                O[j] += wt*(min(p,n) if hit else p)  # gratis selection
                F[j] += wt*(n if hit else p+n)     # always try, charge miss + #50
                U[j] += wt*(min(p,hypothetical) if LO<=w&(SIGN-1)<HI else p)
                cov[j] += wt*bool(hit)
                avail[j] += wt*(LO<=w&(SIGN-1)<HI)
        for i, new in enumerate((O,F,U)):
            logs[i] += sum(k*math.log(v/b) for k,v,b in zip(weights,new,B))
        groups[f"{a}/{fn}"] = {"baseline":B,"free_selection":O,"charge_probe_then_#50":F,
                               "accept_mass":cov,"eligible_mass":avail,
                               "gift_all_eligible_at_cheapest_observed_hit":U,
                               "cheapest_observed_hit":hypothetical}
    return {"per_lane":groups, "ratio_free_selection":math.exp(logs[0]/6),
            "ratio_charge_probe_then_#50":math.exp(logs[1]/6),
            "ratio_gift_all_eligible_at_cheapest_observed_hit":math.exp(logs[2]/6),
            "scope":"three groups only; exp unchanged; all hard/size/tail unchanged; not S"}


def ideal(h):
    log_table = {}
    for n in (12,16,20,24,28,32):
        z = 0.
        for d in h.values():
            B, F = [0.]*3, [0.]*3
            for w,(_,b) in d.items():
                x = min(b,n) if LO<=w&(SIGN-1)<HI else b
                for j,p in enumerate(weight(w)):
                    B[j] += p*b
                    F[j] += p*x
            z += sum(k*math.log(v/b) for k,v,b in zip((.55,.30,.05),F,B))
        log_table[n]=math.exp(z/6)
    return log_table


def merge_template(shape, c):
    t = (RUNTIME/"template.c").read_bytes()
    assert sha(t)==HASH["template.c"]
    # Replace only the two never-hit methods, leaving the exact-c authorities
    # and exp completely unchanged. A zero sentinel cannot be a result on
    # either finite body domain.
    templates = t.decode("utf-8")
    for fn in FN:
        old = (f"static bool fast_{fn}(uint32_t x, uint32_t *out)\n{{\n"
               "    (void)x;\n    (void)out;\n    return false;\n}\n")
        new = (f"static bool fast_{fn}(uint32_t x, uint32_t *out)\n{{\n"
               f"    *out = {shape}_{fn}(x);\n    return *out != 0u;\n}}\n")
        assert templates.count(old)==1
        templates=templates.replace(old,new)
    return c+templates


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--shape", choices=SHAPES, action="append")
    p.add_argument("--emit", choices=SHAPES,
                   help="also emit this full exact-c-fallback diagnostic C source here")
    p.add_argument("--native-only", action="store_true", help="do not overwrite full target receipt")
    args=p.parse_args()
    start = stamp()
    for f in ("template.c", "eik.h"):
        assert sha((RUNTIME/f).read_bytes())==HASH[f]
    h = history()
    shapes = args.shape or list(SHAPES)
    if args.emit:
        assert args.emit in shapes
    isa = None if args.native_only else load_isa()
    trace, raw_isa = [], []
    result = {"start":start, "env":{"python":sys.version,"platform":platform.platform(),
                                    "cpu":os.getenv("PROCESSOR_IDENTIFIER"),
                                    "gcc":sp.check_output([os.environ.get("CC","gcc"),"--version"],
                                                          text=True).splitlines()[0],
                                    "LLVM":None if isa is None else isa.llvm.llvm_version_info},
              "scripts":{"driver_sha256":sha(Path(__file__).read_bytes()),
                         "isa_sha256":sha(TRACE.read_bytes())},
              "pinned_sources":HASH,
              "historical_profile_commit":"c7c132f4513e9b87575578536242d787c9d26813",
              "official_kit":"5a32428ad4aa23bce737d50a738ace24ddeeed2e",
              "archive_reference_commit":"2cc9cc22e1eaf1d409c830e88307fb1e50435d67",
              "git_used": False, "candidate_commit":None, "seed":None,
              "absolute_domain":"1/8 <= abs(x) < 8, sigmoid both signs and tanh both signs",
              "not_score_or_holdout":True, "ideal_full_coverage_cost_ratios":ideal(h), "shapes":{}}
    with TemporaryDirectory(prefix=".sf-build-",dir=HERE) as tmp, ExitStack() as stack:
        work=Path(tmp)
        exact=compile_dll(work,RUNTIME/"template.c","exact")
        stack.callback(release, exact)
        for shape in shapes:
            print(f"{shape} begins at {stamp()}",flush=True)
            tab, up, status, proof = make(shape)
            c, ir = emit(shape,tab)
            src=work/f"{shape}.c"
            src.write_bytes(c.encode("ascii"))
            full_lib = None
            full_src = merge_template(shape,emit(shape,tab,"static ")[0]).encode("utf-8")
            if args.emit == shape:
                full=HERE/f"{shape}-exact-diagnostic.c"
                assert not full.exists() or full.read_bytes()==full_src
                full.write_bytes(full_src)
            full_tmp=work/f"{shape}-fallback.c"
            full_tmp.write_bytes(full_src)
            if len(full_src) <= 256000:
                full_lib=compile_dll(work,full_tmp,shape+"_fallback",sanitize=True)
                stack.callback(release, full_lib)
            lib=compile_dll(work,src,shape,sanitize=True)
            stack.callback(release, lib)
            meta={"proof":proof,"table_bytes":len(tab)*SHAPES[shape][2]*4,
                  "c_bytes":len(c),"c_sha256":sha(src.read_bytes()),"ir_sha256":sha(ir.encode("ascii")),
                  "fallback_diag_c_bytes":len(full_src),"fallback_diag_c_sha256":sha(full_src),
                  "fallback_compiled_under_source_cap":full_lib is not None,"lanes":{},"targets":{},
                  "begin_exact_differential":stamp()}
            grid=extras(shape)
            vals={}
            for fn in FN:
                evaluate=unary(lib,f"{shape}_{fn}")
                ref=unary(exact,f"eik_{fn}")
                fallback=unary(full_lib,f"eik_{fn}") if full_lib is not None else None
                counts, fail, v = Counter(), {}, {}
                for w in sorted(grid[fn]|h["rv32im",fn].keys()):
                    want=ref(w)
                    got=evaluate(w)
                    m, unguarded, phase=model(shape,fn,w,tab,up)
                    assert got==m and (got==0 or got==want), (shape,fn,hx(w),hx(got),hx(want),hx(m))
                    if fallback:
                        assert fallback(w)==want
                    pos=idx(shape,fn,w)
                    group="out" if pos is None else "hit" if got else status[pos[0]]
                    counts[group]+=1
                    if unguarded is not None and unguarded!=want:
                        counts["nominal_unguarded_wrong"]+=1
                        assert not got
                        ex=f"{w>>31}/{((w>>23)&255)-127}"
                        fail.setdefault(ex, {"w":hx(w),"exact":hx(want),"unguarded":hx(unguarded),
                                             "phase":phase,"row":pos[0],
                                             "window":tab[pos[0]][1]>>23})
                    if w in h["rv32im",fn]:
                        assert want==h["rv32im",fn][w][0] == h["thumbv6m",fn][w][0]
                    v[w]=got
                    trace.append([shape,fn,hx(w),hx(want),hx(got),group])
                vals[fn]=v
                meta["lanes"][fn]={"exact_pairs":len(v),"status":counts,"unguarded_examples":fail,
                                    "certified_output_mismatches":0}
            if isa is not None:
                runs={}
                for a, (_,_,_,interp) in ARCH.items():
                    elf, asm = target_obj(isa,ir,a)
                    (HERE/f"{shape}-{a}.s").write_bytes(asm.encode("ascii"))
                    target={}
                    for fn in FN:
                        pc, maps, sizes, reloc = isa.image(elf,f"{shape}_{fn}")
                        run=getattr(isa,interp)
                        counts, pairs = {}, {}
                        for w in sorted(h[a,fn]):
                            v,n=run(pc,maps,w)
                            assert v==vals[fn][w],(a,shape,fn,hx(w),hx(v),hx(vals[fn][w]))
                            pairs[w]=(v,n)
                            p=idx(shape,fn,w)
                            group="hit" if v else "out" if p is None else "pending"
                            counts.setdefault(group,Counter())[n]+=1
                            raw_isa.append([shape,a,fn,hx(w),hx(v),n,h[a,fn][w][1]])
                        runs[a,fn]=pairs
                        target.update({"elf_sha256":sha(elf),"assembly_sha256":sha(asm.encode("ascii")),
                                       "sections":sizes,"relocations":reloc,
                                       fn:{g:slim_hist(d) for g,d in counts.items()}})
                    meta["targets"][a]=target
                meta["cost_proxy"]=cost_proxy(h,runs)
            meta["end"] = stamp()
            result["shapes"][shape]=meta
    suffix=("-" + "-".join(shapes) if shapes != list(SHAPES) else "") + ("-host" if args.native_only else "")
    for name, rows in (("differential",trace),("dual-isa",raw_isa)):
        if rows:
            raw=b"".join(json.dumps(row,separators=(",",":")).encode("ascii")+b"\n" for row in rows)
            packed=gzip.compress(raw,mtime=0)
            (HERE/f"{name}{suffix}.jsonl.gz").write_bytes(packed)
            result[f"{name}_trace"]={"count":len(rows),"raw_sha256":sha(raw),"gzip_sha256":sha(packed)}
    result["end"] = stamp()
    (HERE/f"receipt{suffix}.json").write_bytes((json.dumps(result,indent=2)+"\n").encode("ascii"))
    print(json.dumps({s:{k:v for k,v in x.items() if k in ("table_bytes","targets","cost_proxy")}
                      for s,x in result["shapes"].items()},indent=2))


if __name__=="__main__":
    main()
