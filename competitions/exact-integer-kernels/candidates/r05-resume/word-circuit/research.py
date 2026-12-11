"""Seedless, rational proof and C/LLVM lowering of two word-circuit families."""

from fractions import Fraction as F
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
MISS = 0xffffffff
H = 1 << 23
B = 0x3f000000
SIG_LO, SIG_HI = 127-24, 127-12
TAN_HI = (127-10)*H
REFS = {
    "header": (ROOT/".runtime/eik-r01/eik.h",
               "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"),
    "exact-c": (ROOT/".runtime/eik-r01/template.c",
                "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"),
    "#50": (HERE.parents[1]/"r03-90m/analysis/public-champion-50.c",
             "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_ref(name):
    p, digest = REFS[name]
    assert sha(p.read_bytes()) == digest, p
    return p


def scale(n, s):
    return F(n)*F(2)**s


def val(w):
    e, f = divmod(w, H)
    assert 0 <= e < 255
    return scale(int(e != 0)*H+f, max(e, 1)-150)


def rne(x):
    n, d = x.numerator, x.denominator
    if n == 0:
        return 0
    e = n.bit_length()-d.bit_length()
    if (n < (d << e)) if e >= 0 else ((n << -e) < d):
        e -= 1
    y = scale(x, -max(e-23, -149))
    q, r = divmod(y.numerator, y.denominator)
    q += 2*r > y.denominator or (2*r == y.denominator and q & 1)
    return q if e < -126 else q + (e+126)*H


def exp_bounds(x, degree):
    assert 0 <= x < 1
    p = t = F(1)
    for k in range(1, degree+1):
        t *= x/k
        p += t
    # All terms positive; term ratios in the tail are <= x/(degree+2).
    return p, p + t*x/(degree+1)/(1-x/(degree+2))


def tanh_rne(w):
    for degree in (7, 12, 20):
        lo, hi = exp_bounds(2*val(w), degree)
        a, b = rne((lo-1)/(lo+1)), rne((hi-1)/(hi+1))
        if a == b:
            return a
    raise ArithmeticError(f"uncertified word {w:08x}")


def tanh_cuts(emax=-11):
    """First raw word for each attained correction; edge exceptions separate."""
    out, edges = [], []
    last = 0
    for e in range(-12, emax+1):
        start, end = (e+127)*H, (e+128)*H
        # From the first word whose rounded output is in this binade onward,
        # w-RNE(tanh(w)) is nondecreasing: x-tanh(x) strictly increases.
        # Except for binade-edge double spacing, ties (if any) need care;
        # endpoints of every cut are strictly on their own side by bounds.
        a = start
        while tanh_rne(a) < start:
            edges.append((a, a-tanh_rne(a)))
            a += 1
        b = end-1
        pa = a-tanh_rne(a)
        if pa != last:
            out.append((a, pa))
        for rank in range(pa+1, b-tanh_rne(b)+1):
            l, r = a, b
            while r-l > 1:
                m = (l+r)//2
                if m-tanh_rne(m) < rank:
                    l = m
                else:
                    r = m
            assert l == r-1 and l-tanh_rne(l) == rank-1 and r-tanh_rne(r) == rank
            out.append((r, rank))
        last = b-tanh_rne(b)
    return out, edges


# A deliberately small expression/branch vocabulary. C and LLVM bodies are
# independently emitted from these nodes; no manual favorable IR for one target.
# All non-ashr operations are unsigned i32. ashr is conventional int32_t >>.
def op(name, a, b):
    return (name, a, b)


def seq(*children):
    return children


def let(name, x):
    return ("let", name, x)


def test(x, y, z):
    return ("test", x, y, z)


def ret(x):
    return ("ret", x)


def branch(a, b, y, z):
    return test(op("ult", a, b), y, z)


def programs():
    cuts, edges = tanh_cuts()
    assert [r for _, r in cuts] == [1, 2, 3, 4, 5]
    assert edges == [((127-11)*H, 1)]
    a, b, c, d, e = [2*x for x, _ in cuts]
    magnitude = let("a", op("shl", "w", 1))
    # Paired levels: the second threshold is a borrow, not a second branch.
    def pair(lo, t):
        return seq(ret(op("sub", op("sub", "w", lo), op("uge", "a", t))))

    tan_pair = seq(magnitude, branch("a", b, pair(0, a), seq(ret(MISS))))
    tan_tree = seq(magnitude, branch("a", b, pair(0, a),
        seq(branch("a", d, pair(2, c),
                   seq(branch("a", 2*TAN_HI, pair(4, e), seq(ret(MISS))))))))
    # Tail-cut placement and carry orientation are separate backend choices.
    tan_reassoc = seq(magnitude, branch("a", b,
        seq(ret(op("add", op("sub", "w", 1), op("ult", "a", a)))),
        seq(branch("a", d,
            seq(ret(op("add", op("sub", "w", 3), op("ult", "a", c)))),
            seq(branch("a", 2*TAN_HI,
                seq(ret(op("add", op("sub", "w", 5), op("ult", "a", e)))),
                seq(ret(MISS))))))))
    # Distinct family: mirror the signed RNE lattice around 0.5, changing the
    # binade shift AND the midpoint phase from the same sign bit.
    mag_exp = let("e", op("lshr", op("shl", "w", 1), 24))
    sig_mirror = seq(mag_exp, branch("e", SIG_LO, seq(ret(B)),
        seq(branch("e", SIG_HI+1, seq(
            let("s", op("lshr", "w", 31)),
            let("m1", op("add", op("and", "w", H-1), H-1)),
            let("j", op("sub", op("sub", 127, "e"), "s")),
            let("t", op("xor", "m1", op("sub", 0, "s"))),
            let("r", op("ashr", "t", "j")),
            ret(op("lshr", op("add", 2*B+1, "r"), 1))),
            seq(ret(MISS))))))
    # Portable re-centering of the same mirror. All shifts defined by C11,
    # without relying on int32_t conversion or right shifting a negative.
    sig_unsigned = seq(mag_exp, branch("e", SIG_LO, seq(ret(B)),
        seq(branch("e", SIG_HI+1, seq(
            let("s", op("lshr", "w", 31)),
            let("m1", op("add", op("and", "w", H-1), H-1)),
            let("j", op("sub", op("sub", 127, "e"), "s")),
            let("t", op("add", 2*H, op("xor", "m1", op("sub", 0, "s")))),
            let("r", op("sub", op("lshr", "t", "j"), op("lshr", 2*H, "j"))),
            ret(op("lshr", op("add", 2*B+1, "r"), 1))),
            seq(ret(MISS))))))
    return {
        "wc_tanh_pair": tan_pair, "wc_tanh_tree": tan_tree,
        "wc_tanh_reassoc": tan_reassoc, "wc_sigmoid_mirror": sig_mirror,
        "wc_sigmoid_unsigned": sig_unsigned,
    }, {"tanh_positive_cuts": [f"{x:08x}" for x, _ in cuts],
        "tanh_pair_end_exclusive": f"{b//2:08x}",
        "tanh_tree_end_exclusive": f"{TAN_HI:08x}",
        "tanh_edges_separate_for_proof_only": [[f"{x:08x}", r] for x, r in edges],
        "sigmoid_active_exponents": [SIG_LO-127, SIG_HI-127]}


SYMBOL = {"add": "+", "sub": "-", "shl": "<<", "lshr": ">>",
          "and": "&", "or": "|", "xor": "^", "ult": "<", "uge": ">="}


def c_expr(x):
    if isinstance(x, int):
        return f"{x}u" if x < 128 else f"0x{x:08x}u"
    if isinstance(x, str):
        return x
    name, a, b = x
    a, b = c_expr(a), c_expr(b)
    if name == "ashr":
        return f"(uint32_t)((int32_t){a} >> {b})"
    expr = f"({a} {SYMBOL[name]} {b})"
    return f"(uint32_t){expr}" if name in ("ult", "uge") else expr


def c_func(name, body):
    lines = [f"uint32_t {name}(uint32_t w)", "{"]

    def emit(tree, pad):
        for s in tree:
            if s[0] == "let":
                lines.append(f"{pad}uint32_t {s[1]} = {c_expr(s[2])};")
            elif s[0] == "ret":
                lines.append(f"{pad}return {c_expr(s[1])};")
            else:
                assert s[0] == "test"
                lines.append(f"{pad}if ({c_expr(s[1][1])} < {c_expr(s[1][2])}) {{")
                emit(s[2], pad+"    ")
                lines.append(f"{pad}}} else {{")
                emit(s[3], pad+"    ")
                lines.append(f"{pad}}}")

    emit(body, "    ")
    return "\n".join(lines+["}", ""])


def llvm_func(name, body):
    lines = [f"define dso_local i32 @{name}(i32 %w) nounwind {{", "entry:"]
    n = 0

    def id_():
        nonlocal n
        n += 1
        return f"v{n}"

    def expr(x, env, cond=False):
        if isinstance(x, int):
            return str(x)
        if isinstance(x, str):
            return env[x]
        o, a, b = x
        a, b = expr(a, env), expr(b, env)
        v = "%"+id_()
        icmp = o in ("ult", "uge")
        lines.append(f"  {v} = {'icmp ' if icmp else ''}{o} i32 {a}, {b}")
        if icmp and not cond:
            q = "%"+id_()
            lines.append(f"  {q} = zext i1 {v} to i32")
            return q
        return v

    def emit(tree, env):
        for s in tree:
            if s[0] == "let":
                env[s[1]] = expr(s[2], env)
            elif s[0] == "ret":
                v = expr(s[1], env)
                lines.append(f"  ret i32 {v}")
            else:
                assert s[0] == "test"
                c = expr(s[1], env, True)
                y, z = id_(), id_()
                lines.extend([f"  br i1 {c}, label %{y}, label %{z}", f"{y}:"])
                emit(s[2], dict(env))
                lines.append(f"{z}:")
                emit(s[3], dict(env))

    emit(body, {"w": "%w"})
    return "\n".join(lines+["}", ""])


def generate():
    p, proof = programs()
    src = ("/* Generated by research.py. Integer C11 leaf probes, NOT a contest entry.\n"
           " * 0xffffffff means out of scope, not an RNE value.\n"
           " * `_mirror` assumes target signed conversion/shift; `_unsigned` is portable.\n"
           " */\n\n")
    return src + "\n".join(c_func(k, v) for k, v in p.items()), p, proof


if __name__ == "__main__":
    src, _, proof = generate()
    (HERE/"circuits.c").write_text(src, encoding="ascii", newline="\n")
    print(json.dumps(dict(proof, c_sha256=sha(src.encode("ascii"))), indent=2))
