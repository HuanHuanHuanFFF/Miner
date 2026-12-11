"""One halfword from the input; a literal or a shift plus cyclic base.

The second argument is the unpaid nonlinear correction to a packed secant.
All sums and low products in the probe are modulo 2**32.
"""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
R05 = HERE.parents[1] / "r05-resume"
FN = ("exp", "sigmoid", "tanh")
SIGN = 1 << 31
MASK = SIGN * 2 - 1
U = 1 << 23
INF = 255 * U


def sha(data):
    return sha256(data).hexdigest()


def real_rank(a):
    """Continuous inverse of linear interpolation between adjacent binary32s."""
    assert a > 0
    e = a.numerator.bit_length() - a.denominator.bit_length()
    e -= int(a < F(2)**e)
    e = max(-126, e)
    return min(F(INF), ((e+126)*U + a * F(2)**(23-e)))


@cache
def interval(f, w):
    """Enclose the unrounded absolute output rank. Active domain only."""
    m = w & (SIGN-1)
    e = (m >> 23) - 127
    assert -25 <= e <= 6
    with localcontext() as ctx:
        ctx.prec = 76
        x = Decimal(U + (m & (U-1))) * Decimal(2)**(e-23)
        z = (x * (2 if f == "tanh" else 1)).exp()
        a,b = F(z.next_minus()), F(z.next_plus())
    if f == "exp":
        l,h = (1/b, 1/a) if w & SIGN else (a,b)
    elif f == "sigmoid":
        l,h = (1/(1+b),1/(1+a)) if w & SIGN else (a/(1+a),b/(1+b))
    else:
        l,h = (a-1)/(a+1), (b-1)/(b+1)
    return real_rank(l), real_rank(h)


def floor_at(f, w, s):
    lo,hi = interval(f,w)
    q = (lo+F(1,2)) * (1<<s)
    result = int(q)
    assert int((hi+F(1,2)) * (1<<s)) == result
    return result


def tag(f, sign, e):
    # Nonnegative halfwords are literal high halves, except for the two
    # reserved cases: tanh identity and the exponent-255 payload.
    if e == 128:
        return 0x7fff
    if f == "exp":
        if e <= -25-sign:
            return 0x3f80
        if e >= 7:
            return 0 if sign else 0x7f80
    if f == "sigmoid":
        if e <= -24-sign:
            return 0x3f00
        if e >= (7 if sign else 5):
            return 0 if sign else 0x3f80
    if f == "tanh":
        if e <= -13:
            return 0
        if e >= 4:
            return 0x3f80
    return None


def secant(f, w0, k, limit=1024):
    w1 = w0+(1<<k)-1
    l = interval(f,w0)[0]
    h = interval(f,w1)[1]
    e = ((w0>>23)&255)-127
    sign = w0 >> 31
    kind = "varying"
    if floor_at(f,w0,0) == floor_at(f,w1,0):
        kind = "constant"
        y = floor_at(f,w0,0)
        base = y & 0xffff0000
        s,a,b = 15,0,(y-base)<<15
    elif f == "sigmoid" and e <= -12:
        # sigma moves strictly less than 1 input tick away from its tangent.
        kind = "direct"
        s = 1-e-sign
        a = 1-2*sign
        base = 0x3f000000
        b = (a*(U-w0)+(1<<(s-1))-(1-sign)) & MASK
    else:
        base = round((l+h)/(2<<16))<<16
        for s in range(31,0,-1):
            a = round((h-l)*(1<<s)/(w1-w0))
            q0,q1 = (floor_at(f,w,s)-(base<<s) for w in (w0,w1))
            if -limit <= a < limit and -SIGN <= min(q0,q1) <= max(q0,q1) < SIGN:
                b = (q0-a*w0) & MASK
                break
        else:
            raise ArithmeticError((f,w0,k))
    t = ((a<<21) | (s<<16) | (base>>16)) & MASK
    assert base==(t << 16)&MASK and 1<=s<=31
    return (t,b,w0,k,kind)


def build():
    result = {}
    for f in FN:
        tags, rows = [], []
        for p in range(512):
            e,sign = (p&255)-127,p>>8
            d = tag(f,sign,e)
            if d is None:
                bits = max(0,e+4) if e<=2 else {3:5,4:4,5:3,6:3}[e]
                k = 23-bits
                w0 = p<<23
                if f=="tanh" and sign:
                    # Use the same cells; restore the sign at the end.
                    d = (k<<11) | ((tags[p-256]-(SIGN>>k)) & 511)
                else:
                    delta = (len(rows)-(w0>>k)) & 511
                    d = (k<<11) | delta
                    rows.extend(secant(f,w0+(j<<k),k) for j in range(1<<bits))
                assert d>=32768 and len(rows)<=512
            tags.append(d)
        result[f] = (tags,rows)
    return result


def flat_build():
    # Collapse both lookups into a single signed-binade record. T<2^31 is
    # a complete literal; T>=2^31 now has a signed 10-bit slope instead.
    result={}
    for f in FN:
        rows=[]
        for p in range(512):
            e,sign=(p&255)-127,p>>8
            d=tag(f,sign,e)
            w0=p<<23
            if d is not None:
                kind="payload" if d==0x7fff else ("tiny" if e<0 else "large")
                rows.append((d<<16,0,w0,23,kind))
            else:
                t,b,_,k,kind=secant(f,w0,23,512)
                t|=SIGN
                if f=="tanh" and sign:
                    t|=32768
                rows.append((t,b,w0,k,kind))
        result[f]=(None,rows)
    return result


def flat_feed(f,w,bank):
    i=w>>23
    t,b,w0,k,kind=bank[1][i]
    if t<SIGN:
        return -1,0,kind
    if kind!="varying":
        return i,0,kind
    a=(((t>>21)&1023)^512)-512
    s=(t>>16)&31
    q=floor_at(f,w,s)-((t&32767)<<(s+16))
    assert -SIGN<=q<SIGN
    return i,(q-a*w-b)&MASK,kind


def flat_emit(data):
    c=["/* One signed-binade read. Probe only: r supplied externally. */",
       "typedef struct { uint32_t t, b; } Cell;"]
    ir=[]
    for f,(_,rows) in data.items():
        c.append(f"static const Cell {f}_cells[512] = {{")
        c.extend(f"    {{0x{t:08x}u, 0x{b:08x}u}}," for t,b,*_ in rows)
        c.append("};")
        lim={"exp":"(w >> 31 ? 0u : 0x7f800000u)",
             "sigmoid":"(w >> 31 ? 0u : 0x3f800000u)",
             "tanh":"((w & 0x80000000u) | 0x3f800000u)"}[f]
        literal="t ? (t | (w & 0x80000000u)) : w" if f=="tanh" else "t"
        c.append(f"""
uint32_t probe_{f}(uint32_t w, uint32_t r)
{{
    Cell row = {f}_cells[w >> 23];
    uint32_t t = row.t;
    if (t < 0x80000000u) {{
        if (t == 0x7fff0000u)
            return (w << 1) == 0xff000000u ? {lim} : (w | 0x00400000u);
        return {literal};
    }}
    uint32_t a = (uint32_t)((int32_t)(t << 1) >> 22);
    uint32_t p = a*w + row.b + r;
    return (t << 16) + (uint32_t)((int32_t)p >> ((t >> 16) & 31u));
}}
""")
        rd=", ".join(f"[2 x i32] [i32 {t}, i32 {b}]" for t,b,*_ in rows)
        payload = ("  %lim = or i32 %sign, 1065353216" if f=="tanh" else
            f"  %pos = icmp sge i32 %w, 0\n  %lim = select i1 %pos, i32 {INF if f=='exp' else 0x3f800000}, i32 0")
        tiny = ("""  %id = icmp eq i32 %t, 0
  %v = or i32 %t, %sign
  %val = select i1 %id, i32 %w, i32 %v
  ret i32 %val""" if f=="tanh" else "  ret i32 %t")
        ir.append(f"""
@{f}_cells = internal constant [512 x [2 x i32]] [{rd}], section ".rodata.{f}cells", align 4
define dso_local i32 @probe_{f}(i32 %w, i32 %r) nounwind {{
entry:
  %sign = and i32 %w, -2147483648
  %i = lshr i32 %w, 23
  %tp = getelementptr inbounds [512 x [2 x i32]], ptr @{f}_cells, i32 0, i32 %i, i32 0
  %bp = getelementptr inbounds i32, ptr %tp, i32 1
  %t = load i32, ptr %tp, align 4
  %lit = icmp sge i32 %t, 0
  br i1 %lit, label %literal, label %active
literal:
  %special = icmp eq i32 %t, 2147418112
  br i1 %special, label %payload, label %immediate
payload:
  %x = shl i32 %w, 1
  %inf = icmp eq i32 %x, -16777216
  %nan = or i32 %w, 4194304
{payload}
  %quiet = select i1 %inf, i32 %lim, i32 %nan
  ret i32 %quiet
immediate:
{tiny}
active:
  %b = load i32, ptr %bp, align 4
  %twice = shl i32 %t, 1
  %a = ashr i32 %twice, 22
  %m = mul i32 %a, %w
  %biased = add i32 %m, %b
  %p = add i32 %biased, %r
  %field = lshr i32 %t, 16
  %s = and i32 %field, 31
  %delta = ashr i32 %p, %s
  %high = shl i32 %t, 16
  %y = add i32 %high, %delta
  ret i32 %y
}}
""")
    return ("\n".join(c)+"\n").encode("ascii"),"\n".join(ir)


def feed(f,w,bank):
    """Nonlinear source for the probe. No exact-c answers are read by it."""
    d = bank[0][w>>23]
    if d<32768:
        return -1,0,("payload" if d==32767 else "tiny" if (w>>23)&255<127 else "large")
    i = ((w>>(d>>11))+d) & 511
    t,b,w0,k,kind = bank[1][i]
    assert k==d>>11
    m = (w & (SIGN-1)) if f=="tanh" else w
    assert w0<=m<w0+(1<<k)
    if kind!="varying":
        return i,0,kind
    a = (t-2*SIGN if t>=SIGN else t)>>21
    s = (t>>16)&31
    q = floor_at(f,m,s)-((t&65535)<<(s+16))
    assert -SIGN<=q<SIGN
    return i,(q-a*m-b)&MASK,kind


def emit(data):
    c = ["/* Probe only: r is an externally supplied exact secant defect. */",
         "typedef struct { uint32_t t, b; } Cell;"]
    ir = []
    for f, (tags,rows) in data.items():
        n=len(rows)
        c.append(f"static const uint16_t {f}_code[512] = {{")
        for i in range(0,512,12):
            c.append("    "+", ".join(f"0x{d:04x}" for d in tags[i:i+12])+",")
        c.extend(["};",f"static const Cell {f}_cells[{n}] = {{"])
        c.extend(f"    {{0x{t:08x}u, 0x{b:08x}u}}," for t,b,*_ in rows)
        c.append("};")
        small, infty, shape, end = {
            "exp": ("","(w >> 31 ? 0u : 0x7f800000u)", "d << 16","y"),
            "sigmoid": ("","(w >> 31 ? 0u : 0x3f800000u)","d << 16","y"),
            "tanh": ("        if (!d) return w;\n","((w & 0x80000000u) | 0x3f800000u)",
                     "(d << 16) | (w & 0x80000000u)","y ^ (w & 0x80000000u)")
        }[f]
        arg = "(w & 0x7fffffffu)" if f=="tanh" else "w"
        operand = "%abs" if f=="tanh" else "%w"
        c.append(f"""
uint32_t probe_{f}(uint32_t w, uint32_t r)
{{
    uint32_t d = {f}_code[w >> 23];
    if (d < 32768u) {{
        if (d == 32767u)
            return (w << 1) == 0xff000000u ? {infty} : (w | 0x00400000u);
{small}        return {shape};
    }}
    uint32_t i = (d + (w >> (d >> 11))) & 511u;
    Cell row = {f}_cells[i];
    uint32_t a = (uint32_t)((int32_t)row.t >> 21);
    uint32_t p = a*{arg} + row.b + r;
    uint32_t y = (row.t << 16) + (uint32_t)((int32_t)p >> ((row.t >> 16) & 31u));
    return {end};
}}
""")
        td=", ".join(f"i16 {d}" for d in tags)
        rd=", ".join(f"[2 x i32] [i32 {t}, i32 {b}]" for t,b,*_ in rows)
        payload = ("  %lim = or i32 %sign, 1065353216" if f=="tanh" else
            f"  %pos = icmp sge i32 %w, 0\n  %lim = select i1 %pos, i32 {INF if f=='exp' else 0x3f800000}, i32 0")
        tiny = ("""  %id = icmp eq i32 %d, 0
  %v = or i32 %base, %sign
  %val = select i1 %id, i32 %w, i32 %v
  ret i32 %val""" if f=="tanh" else "  ret i32 %base")
        end = "  %out = xor i32 %y, %sign\n  ret i32 %out" if f=="tanh" else "  ret i32 %y"
        ir.append(f"""
@{f}_code = internal constant [512 x i16] [{td}], section ".rodata.{f}code", align 2
@{f}_cells = internal constant [{n} x [2 x i32]] [{rd}], section ".rodata.{f}cells", align 4
define dso_local i32 @probe_{f}(i32 %w, i32 %r) nounwind {{
entry:
  %sign = and i32 %w, -2147483648
  %h = lshr i32 %w, 23
  %dp = getelementptr inbounds [512 x i16], ptr @{f}_code, i32 0, i32 %h
  %d16 = load i16, ptr %dp, align 2
  %d = zext i16 %d16 to i32
  %lit = icmp ult i32 %d, 32768
  br i1 %lit, label %literal, label %active
literal:
  %special = icmp eq i32 %d, 32767
  br i1 %special, label %payload, label %immediate
payload:
  %x = shl i32 %w, 1
  %inf = icmp eq i32 %x, -16777216
  %nan = or i32 %w, 4194304
{payload}
  %quiet = select i1 %inf, i32 %lim, i32 %nan
  ret i32 %quiet
immediate:
  %base = shl i32 %d, 16
{tiny}
active:
  %k = lshr i32 %d, 11
  %prefix = lshr i32 %w, %k
  %sum = add i32 %prefix, %d
  %i = and i32 %sum, 511
  %tp = getelementptr inbounds [{n} x [2 x i32]], ptr @{f}_cells, i32 0, i32 %i, i32 0
  %bp = getelementptr inbounds i32, ptr %tp, i32 1
  %t = load i32, ptr %tp, align 4
  %b = load i32, ptr %bp, align 4
  %a = ashr i32 %t, 21
  %abs = and i32 %w, 2147483647
  %m = mul i32 %a, {operand}
  %biased = add i32 %m, %b
  %p = add i32 %biased, %r
  %field = lshr i32 %t, 16
  %s = and i32 %field, 31
  %delta = ashr i32 %p, %s
  %high = shl i32 %t, 16
  %y = add i32 %high, %delta
{end}
}}
""")
    return ("\n".join(c)+"\n").encode("ascii"),"\n".join(ir)
