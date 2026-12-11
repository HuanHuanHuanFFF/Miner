"""Generate the implicit inverse-word atlas, as C11 and equivalent LLVM IR.

No contest corpus, champion source, or forward output fit. The analytic
coefficients describe ln of a normalized positive integer. The tiny search
brackets bound *ranks*, and are not used as output values.
"""
from decimal import Decimal as D, localcontext
from pathlib import Path
import operator

from census import HERE, XHI, XLO, word


MASK = (1 << 32)-1
Q = 1 << 29
SIGN = 1 << 31
ENDMISS = 0
AMBIGUOUS = 1

def array(rows, typ="i32"):
    return f"[{len(rows)} x {typ}]"


class Source:
    """Straight-line C/IR generator, with early returns and select."""
    sym = {"add":"+", "sub":"-", "mul":"*", "shl":"<<", "lshr":">>",
           "and":"&", "or":"|", "xor":"^", "eq":"==", "ult":"<", "uge":">="}
    predicates = {"eq", "ult", "uge"}

    def __init__(self, name, args, internal=True):
        self.name, self.args = name, args
        decl = "static inline " if internal else ""
        sig = ", ".join(f"uint32_t {a}" for a in args)
        self.c = [f"{decl}uint32_t {name}({sig})", "{"]
        llvm = ", ".join(f"i32 %{a}" for a in args)
        link = "internal " if internal else "dso_local "
        attr = " alwaysinline" if internal else ""
        self.ir = [f"define {link}i32 @{name}({llvm}){attr} nounwind {{", "entry:"]
        self.n = 0
        self.guards = 0

    @staticmethod
    def cv(x):
        return f"{x& MASK}u" if isinstance(x,int) else x

    @staticmethod
    def irv(x):
        return str(x& MASK) if isinstance(x,int) else "%"+x

    def emit(self, c, ir, ty="uint32_t"):
        name = f"v{self.n}"
        self.n += 1
        v = self.irv(name)
        self.c.append(f"    {ty} {name} = {c};")
        self.ir.extend(f"  {x}" for x in ir.format(v=v).splitlines())
        return name

    def op(self, k, a, b):
        name = "icmp "+k if k in self.predicates else k
        return self.emit(f"{self.cv(a)} {self.sym[k]} {self.cv(b)}",
                         f"{{v}} = {name} i32 {self.irv(a)}, {self.irv(b)}",
                         "bool" if k in self.predicates else "uint32_t")

    def pick(self, p, a, b):
        return self.emit(f"{p} ? {self.cv(a)} : {self.cv(b)}",
                         f"{{v}} = select i1 %{p}, i32 {self.irv(a)}, i32 {self.irv(b)}")

    def call(self, fun, *args):
        return self.emit(f"{fun}({', '.join(map(self.cv,args))})",
                         f"{{v}} = call i32 @{fun}({', '.join('i32 '+self.irv(a) for a in args)})")

    def load(self, name, i, n, size=4):
        ty = f"i{size*8}"
        ll = f"{{v}}_p = getelementptr inbounds [{n} x {ty}], ptr @{name}, i32 0, i32 {self.irv(i)}"
        ll += f"\n{{v}}{'_b' if size!=4 else ''} = load {ty}, ptr {{v}}_p, align {size}"
        if size != 4:
            ll += f"\n{{v}} = zext {ty} {{v}}_b to i32"
        return self.emit(f"{name}[{self.cv(i)}]",ll)

    def guard(self, p, value):
        i = self.guards
        self.guards += 1
        self.c.append(f"    if ({p}) return {self.cv(value)};")
        self.ir += [f"  br i1 %{p}, label %r{i}, label %p{i}",f"r{i}:",
                    f"  ret i32 {self.irv(value)}",f"p{i}:"]

    def ret(self, v):
        self.c += [f"    return {self.cv(v)};", "}", ""]
        self.ir += [f"  ret i32 {self.irv(v)}", "}", ""]
        return self


def tables():
    with localcontext() as c:
        c.prec = 85
        def stable_near(x):
            a, b = round(x-D("1e-69")), round(x+D("1e-69"))
            assert a == b
            return a
        logs = [stable_near((D(i)/256).ln()*Q) for i in range(256,512)]
        rec = [round(D(1 << 28)/i) for i in range(256,512)]
        powers = [stable_near(D(2).ln()*k*Q) & MASK for k in range(13)]
        lz = [8-i.bit_length() for i in range(256)]
        br = []
        for sign in range(3):  # sigmoid+, sigmoid-, tanh magnitude at y/2
            for i in range(8):
                def model(y):
                    z = 1 / (1+D(y).exp())
                    return (1-z, z, 1-2*z)[sign]
                ends = sorted(word(model(y)) for y in (max(D(".25"),D(i)), D(i+1)))
                # Decimal precision exceeds binary32 by >50 places. A one-
                # word margin also avoids relying on any host double rounding.
                br += [ends[0]-1, ends[1]+1]
        return {"logs": (logs,4), "recs": (rec,4), "ln2": (powers,4),
                "lz8": (lz,1), "bracket": (br,4)}


def x_fixed():
    p = Source("x_fixed", ["raw"])
    f = p.op
    m = f("or",f("and","raw",0x7fffff),0x800000)
    sh = f("sub",f("lshr","raw",23),121)  # e+6, Q29
    return p.ret(f("shl",m,sh))


def normalized_residue():
    p = Source("residue", ["n"])
    f = p.op
    h = f("sub",f("lshr","n",23),256)
    r = f("and","n",0x7fffff)
    R = p.load("recs",h,256)
    a = f("mul",f("lshr",r,11),R)
    b = f("lshr",f("mul",f("and",r,2047),R),11)
    return p.ret(f("lshr",f("add",a,b),11))


def frac_log(cubic):
    p = Source("frac_c" if cubic else "frac_q", ["n"])
    f = p.op
    h = f("sub",f("lshr","n",23),256)
    a = p.load("logs",h,256)
    z = p.call("residue","n")
    zz = f("lshr",z,5)
    t = f("lshr",f("mul",zz,zz),20)
    est = f("sub",f("add",a,z),t)
    if cubic:
        k = f("lshr",f("mul",t,f("lshr",z,3)),25)
        est = f("add",est,f("lshr",f("mul",k,11),5))
    return p.ret(est)


def norm_complement(which):
    p = Source(which+"_comp", ["d","m"])
    f = p.op
    # For d=25 we know 2^13 <= 2^25-m < 2^24. The other branch
    # normalizes without CLZ or ever constructing 2^d in C.
    near = f("eq","d",25)
    x = f("sub",1 << 25,"m")
    small = f("ult",x,1 << 16)
    top = f("lshr",x,p.pick(small,8,16))
    sh = f("add",p.load("lz8",top,256,size=1),p.pick(small,16,8))
    near_value = f("shl",x,sh) if which=="norm" else f("sub",31,sh)
    if which == "ex":
        other = f("sub","d",1)
    else:
        large = f("uge","d",33)
        s1 = f("and",f("sub",32,"d"),31)
        s2 = f("and",f("sub","d",32),31)
        round_up = f("sub",f("shl",1,s2),1)
        # The non-selected side also uses defined constant-width shifts.
        narrow = f("shl","m",s1)
        wide = f("lshr",f("add","m",round_up),s2)
        other = f("sub",0,p.pick(large,wide,narrow))
    return p.ret(p.pick(near,near_value,other))


def threshold(cubic):
    p = Source("log_c" if cubic else "log_q", ["j","kind"])
    f = p.op
    d = f("sub",151,f("lshr","j",23))     # D = 2^(24-e)
    m = f("or",f("shl",f("and","j",0x7fffff),1),0x1000001)
    n0 = f("shl",m,7)
    n1 = p.call("norm_comp",d,m)
    ex1 = p.call("ex_comp",d,m)
    is_t = f("eq","kind",2)
    is_m = f("eq","kind",1)
    # This also evaluates an unselected norm for sigmoid with d > 31.
    n2 = f("add",0x80000000, f("shl",m,f("and",f("sub",31,d),31)))
    exa = p.pick(is_t,d,24)
    norm_a = p.pick(is_t,n2,n0)
    diff = p.pick(is_m,f("sub",ex1,24),f("sub",exa,ex1))
    whole = p.load("ln2",diff,13)
    fun = "frac_c" if cubic else "frac_q"
    a = p.call(fun,norm_a)
    b = p.call(fun,n1)
    return p.ret(f("add",whole,p.pick(is_m,f("sub",b,a),f("sub",a,b))))


def decision():
    p = Source("cut", ["fixed","j","kind"])
    f = p.op
    def direction(d):
        return f("xor",f("lshr",d,31),1)
    dq = f("sub","fixed",p.call("log_q","j","kind"))
    p.guard(f("uge",f("add",dq,16),33),direction(dq))
    dc = f("sub","fixed",p.call("log_c","j","kind"))
    # Status 0/1 = below/above; 4/5 = below/above after cubic;
    # 2 = undecided and must call a genuine fallback.
    p.guard(f("ult",f("add",dc,7),15),2)
    return p.ret(f("or",direction(dc),4))


def probe():
    p = Source("probe_cut",["raw","j","kind"],internal=False)
    f = p.op
    p.guard(f("uge",f("sub","raw",XLO),XHI-XLO),3)
    p.guard(f("uge","kind",3),3)
    u = p.call("x_fixed","raw")
    b = f("shl",f("add",f("shl","kind",3),f("lshr",u,29)),1)
    lo = p.load("bracket",b,48)
    hi = p.load("bracket",f("add",b,1),48)
    p.guard(f("uge",f("sub","j",lo),f("sub",hi,lo)),3)
    return p.ret(p.call("cut",u,"j","kind"))


C_SOLVE = """\
/* Internal bracket enumeration, not an official entry. The fallback driver
   turns 0/1 into exact-c calls; never treats these sentinels as results. */
uint32_t solve_atlas(uint32_t w, uint32_t is_t)
{
    uint32_t sign = w >> 31;
    uint32_t raw = (w & 0x7fffffffu) + (is_t << 23);
    if (raw - 0x3e800000u >= 0x02800000u || is_t > 1u)
        return 0u;
    uint32_t kind = is_t ? 2u : sign;
    uint32_t u = x_fixed(raw);
    uint32_t b = ((kind << 3) + (u >> 29)) << 1;
    uint32_t lo = bracket[b];
    uint32_t hi = bracket[b+1u];
    while (lo < hi) {
        uint32_t j = lo + ((hi-lo) >> 1);
        uint32_t r = cut(u,j,kind);
        if (r == 2u)
            return 1u;
        if ((r & 1u) ^ (kind == 1u))
            lo = j + 1u;
        else
            hi = j;
    }
    return lo | ((is_t & sign) << 31);
}
"""

IR_SOLVE = f"""\
define dso_local i32 @solve_atlas(i32 %w, i32 %is_t) nounwind {{
entry:
  %sign = lshr i32 %w, 31
  %mag = and i32 %w, 2147483647
  %sc = shl i32 %is_t, 23
  %raw = add i32 %mag, %sc
  %off = sub i32 %raw, {XLO}
  %out = icmp uge i32 %off, {XHI-XLO}
  %badfun = icmp ugt i32 %is_t, 1
  %bad = or i1 %out, %badfun
  br i1 %bad, label %outside, label %begin
outside:
  ret i32 0
begin:
  %t = icmp ne i32 %is_t, 0
  %kind = select i1 %t, i32 2, i32 %sign
  %u = call i32 @x_fixed(i32 %raw)
  %kd = shl i32 %kind, 3
  %bin = lshr i32 %u, 29
  %ix = add i32 %kd, %bin
  %b = shl i32 %ix, 1
  %b2 = add i32 %b, 1
  %lp = getelementptr inbounds [48 x i32], ptr @bracket, i32 0, i32 %b
  %hp = getelementptr inbounds [48 x i32], ptr @bracket, i32 0, i32 %b2
  %l = load i32, ptr %lp, align 4
  %h = load i32, ptr %hp, align 4
  br label %loop
loop:
  %lo = phi i32 [%l, %begin], [%next_lo, %back]
  %hi = phi i32 [%h, %begin], [%next_hi, %back]
  %done = icmp uge i32 %lo, %hi
  br i1 %done, label %good, label %mid
mid:
  %gap = sub i32 %hi, %lo
  %half = lshr i32 %gap, 1
  %j = add i32 %lo, %half
  %r = call i32 @cut(i32 %u, i32 %j, i32 %kind)
  %unc = icmp eq i32 %r, 2
  br i1 %unc, label %miss, label %back
back:
  %r1 = trunc i32 %r to i1
  %desc = icmp eq i32 %kind, 1
  %right = xor i1 %r1, %desc
  %j1 = add i32 %j, 1
  %next_lo = select i1 %right, i32 %j1, i32 %lo
  %next_hi = select i1 %right, i32 %hi, i32 %j
  br label %loop
miss:
  ret i32 1
good:
  %s0 = and i32 %is_t, %sign
  %s = shl i32 %s0, 31
  %y = or i32 %lo, %s
  ret i32 %y
}}
"""


def write_source(path=HERE):
    tb = tables()
    c = ["/* Generated by build_atlas.py; C11 integer research, not an entry. */"]
    ir = []
    for name,(rows,size) in tb.items():
        ty = f"i{size*8}"
        dim = array(rows,ty)
        c += [f"static const uint{size*8}_t {name}[{len(rows)}] = {{"]
        c += ["    "+", ".join(f"{z}u" for z in rows[i:i+8])+"," for i in range(0,len(rows),8)]
        c += ["};", ""]
        ir += [f"@{name} = internal unnamed_addr constant {dim} ["+
               ", ".join(f"{ty} {z}" for z in rows)+f"], align {size}"]
    steps = [x_fixed(),normalized_residue(),frac_log(False),frac_log(True),
             norm_complement("ex"),norm_complement("norm"),
             threshold(False),threshold(True),decision(),probe()]
    for p in steps:
        c += p.c
        ir += p.ir
    c += [C_SOLVE]
    ir += [IR_SOLVE]
    (path/"atlas.c").write_text("\n".join(c),encoding="ascii",newline="\n")
    (path/"atlas.ll").write_text("\n".join(ir),encoding="ascii",newline="\n")
    return sum(len(rows)*size for rows,size in tb.values())


if __name__=="__main__":
    print("table bytes",write_source())
