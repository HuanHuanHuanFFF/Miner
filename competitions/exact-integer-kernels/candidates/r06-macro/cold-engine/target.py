"""LLVM 20 companion probe. Includes the shared raw dispatch and on-demand lift.

The branch predicate is supplied by the exact host endpoint test. This lets us
stop the experiment before paying for projected rational rounding in target C.
"""
from importlib import util
from types import SimpleNamespace
from model import HERE, LO, HI, SIGN, INF, ONE, sha


def helpers():
    p = HERE.parent/"modular-rank-lift/common.py"
    assert sha(p) == "532800042611877a4fa3935d750454b5170f639db124972e6a352ec8dab6fd7d"
    s = util.spec_from_file_location("bank_isa", p)
    h = util.module_from_spec(s)
    s.loader.exec_module(h)
    trace = h.t.TRACE
    assert sha(trace) == "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    src = trace.read_text(encoding="utf-8")
    # Three i32 arguments and an i64 return. Extend RV MUL to MULHU.
    for a, b in (
        ("STACK, word\n", "STACK, word[0]\n    r[11], r[12] = word[1:]\n"),
        ("word, STACK, STOP | 1", "word[0], STACK, STOP | 1\n    r[1], r[2] = word[1:]"),
        ("return r[10], count", "return (r[11]<<32)|r[10], count"),
        ("return r[0], count", "return (r[1]<<32)|r[0], count"),
        ("assert f == 0\n                w = u * v",
         "assert f in (0,3)\n                w = (u*v) >> (32 if f else 0)")):
        assert src.count(a) == 1, a
        src = src.replace(a, b)
    h.t.TRACE = SimpleNamespace(read_text=lambda **kw: src)
    try:
        return h.t, h.isa()
    finally:
        h.t.TRACE = trace


def ir(arch, bank):
    lines = []
    for name, bits, values in zip(("top", "bottom", "exps"), (32, 32, 8), bank, strict=True):
        seq = ", ".join(f"i{bits} {v}" for v in values)
        lines.append(f"@{name} = internal constant [{len(values)} x i{bits}] [{seq}], align 4")
    lines += ["define dso_local i64 @probe(i32 %w, i32 %f, i32 %need) nounwind {", "entry:"]

    def put(cmd):
        x = f"%r{len(lines)}"
        lines.append(f"  {x} = {cmd}")
        return x

    def op(k, a, b, ty="i32"):
        return put(f"{k} {ty} {a}, {b}")

    def sel(c, x, y):
        return put(f"select i1 {c}, i32 {x}, i32 {y}")

    def zx(a):
        return put(f"zext i32 {a} to i64")

    def branch(test, yes, no):
        lines.extend([f"  br i1 {test}, label %{yes}, label %{no}", f"{yes}:"])

    def ret(y):
        lines.append(f"  ret i64 {y}")

    def load(name, i):
        ty, n, alignment = ("i8", 128, 1) if name == "exps" else ("i32", 448, 4)
        ptr = put(f"getelementptr inbounds [{n} x {ty}], ptr @{name}, i32 0, i32 {i}")
        v = put(f"load {ty}, ptr {ptr}, align {alignment}")
        return put(f"zext i8 {v} to i32") if name == "exps" else v

    def mulhi(x, y):
        if arch == "rv32im":
            prod = op("mul", zx(x), zx(y), "i64")
            t = op("lshr", prod, 32, "i64")
            return put(f"trunc i64 {t} to i32")
        x0, x1 = op("and", x, 65535), op("lshr", x, 16)
        y0, y1 = op("and", y, 65535), op("lshr", y, 16)
        t = op("add", op("mul", x1, y0), op("lshr", op("mul", x0, y0), 16))
        r = op("add", op("mul", x0, y1), op("and", t, 65535))
        return op("add", op("mul", x1, y1), op("add", op("lshr", t, 16), op("lshr", r, 16)))

    m = op("and", "%w", SIGN-1)
    tanh, exp = op("icmp eq", "%f", 2), op("icmp eq", "%f", 0)
    lo = sel(tanh, LO[2], sel(exp, LO[0], LO[1]))
    hi = sel(tanh, HI[2], HI[0])
    branch(op("icmp ult", m, lo), "tiny", "checkmax")
    ret(zx(sel(tanh, "%w", sel(exp, ONE, ONE-(1 << 23)))))
    lines.append("checkmax:")
    branch(op("icmp uge", m, hi), "huge", "body")
    sign = op("and", "%w", SIGN)
    huge = sel(tanh, op("or", sign, ONE), sel(op("icmp eq", sign, 0), sel(exp, INF, ONE), 0))
    ret(zx(sel(op("icmp ugt", m, INF), op("or", "%w", 1 << 22), huge)))
    lines.append("body:")
    mant = op("or", op("and", m, 0x7fffff), 1 << 23)
    s = op("sub", op("lshr", m, 23), sel(tanh, 101, 102))
    l = op("shl", mant, s)
    r = op("lshr", op("lshr", mant, 1), op("sub", 31, s))
    k = op("lshr", r, 16)
    frac = op("or", op("shl", r, 14), op("lshr", l, 18))
    ix = [k] + [op("add", 128 + 64*i, op("and", op("lshr", frac, 24-6*i), 63))
                for i in range(5)]
    h = [load("top", i) for i in ix]
    a = [h[0]]
    for x in h[1:]:
        a.append(mulhi(a[-1], x))
    branch(op("icmp eq", "%need", 0), "early", "more")
    ret(op("or", op("shl", zx(load("exps", k)), 32, "i64"), zx(a[-1]), "i64"))
    lines.append("more:")
    d = load("bottom", k)
    for i in range(1, 6):
        t = op("lshr", op("mul", a[i-1], h[i]), 4)
        u = mulhi(a[i-1], load("bottom", ix[i]))
        d = op("add", t, op("add", u, mulhi(d, h[i])))
    c = op("shl", op("and", l, (1 << 18)-1), 12)
    b = op("add", op("shl", zx(a[-1]), 28, "i64"), zx(d), "i64")
    ret(op("sub", b, zx(mulhi(a[-1], c)), "i64"))
    lines.append("}")
    return "\n".join(lines)+"\n"
