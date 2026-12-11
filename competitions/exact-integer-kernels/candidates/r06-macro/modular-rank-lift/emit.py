"""Build the C and the companion LLVM from one typed operation list."""
from common import N, ROWS, LO, HI, SIG_OFF, Q, K, S, SIGN, M, HI_A, E_UNIT


class Emit:
    sym = {"add":"+","sub":"-","mul":"*","and":"&","or":"|","lshr":">>","shl":"<<",
           "uge":">=","eq":"==","ne":"!="}
    icmp = frozenset(("uge","eq","ne"))

    def __init__(self, name):
        self.c = [f"uint32_t {name}(uint32_t w)", "{"]
        self.ll = [f"define dso_local i32 @{name}(i32 %w) {{","entry:"]
        self.bails = {}

    @staticmethod
    def cval(v):
        return f"{v%M}u" if isinstance(v,int) else v

    @staticmethod
    def lval(v):
        return str(v%M) if isinstance(v,int) else "%"+v

    def op(self, n, op, x, y):
        a,b = map(self.cval,(x,y))
        u,v = map(self.lval,(x,y))
        if op == "ashr":
            self.c += [f"    uint32_t {n} = (({a} ^ 0x80000000u) >> {b}) - (0x80000000u >> {b});"]
        else:
            self.c += [f"    uint32_t {n} = {a} {self.sym[op]} {b};"]
        op = f"icmp {op}" if op in self.icmp else op
        self.ll += [f"  %{n} = {op} i32 {u}, {v}"]
        return n

    def select(self, n, cond, x, y):
        self.c += [f"    uint32_t {n} = {cond} ? {self.cval(x)} : {self.cval(y)};"]
        self.ll += [f"  %{n} = select i1 %{cond}, i32 {self.lval(x)}, i32 {self.lval(y)}"]
        return n

    def load(self, n, plane, idx):
        self.c += [f"    uint32_t {n} = mrl_bank[{plane}][{idx}];"]
        self.ll += [f"  %{n}_ptr = getelementptr inbounds [3 x [{ROWS} x i32]], ptr @mrl_bank,"
                    f" i32 0, i32 {plane}, i32 %{idx}",
                    f"  %{n} = load i32, ptr %{n}_ptr, align 4"]
        return n

    def guard(self, cond, v):
        dest = self.bails.setdefault(v,f"return_{v}")
        self.c += [f"    if ({cond}) return {v}u;"]
        self.ll += [f"  br i1 %{cond}, label %{dest}, label %{cond}_ok",f"{cond}_ok:"]

    def finish(self, ret):
        self.c += [f"    return {ret};", "}"]
        self.ll += [f"  ret i32 %{ret}"]
        for code,label in self.bails.items():
            self.ll += [f"{label}:",f"  ret i32 {code}"]
        return "\n".join(self.c),"\n".join(self.ll+["}"])


def body(fn, guarded):
    sig = fn=="sigmoid"
    g = Emit(("mrl_" if guarded else "unguarded_")+fn)
    f = g.op
    m = f("mag","and","w",SIGN-1)
    sign = f("sgn","and","w",SIGN)
    u = f("off","sub",m,LO+(SIG_OFF if sig else 0))
    g.guard(f("outside","uge",u,HI-LO),0)
    j = f("row","lshr",u,N.bit_length()-1)
    tag = g.load("tag",1,j)
    g.guard(f("seam","eq",tag,0),0)
    v = f("in_row","and",u,N-1)
    v = f("t","sub",v,N//2)
    pd = g.load("p0",0,j)
    cd = g.load("packed",2,j)
    ah = f("a_bits","lshr",tag,HI_A)
    ah = f("a_high","and",ah,(1<<(23-HI_A))-1)
    h = f("linear","mul",ah,v)
    alo = f("a_low","and",tag,(1<<HI_A)-1)
    c = f("curve","lshr",cd,17)
    cp = f("curve_lowprod","mul",c,v)
    cf = f("bend","ashr",cp,S.bit_length()-1)
    fl = f("fine_slope","sub",alo,cf)
    cr = f("fine_prod","mul",v,fl)
    hs = f("linear_lo","shl",h,HI_A)
    pn = f("p_inc","add",pd,hs)
    phase = f("phase","add",pn,cr)
    pm = f("e_bits","lshr",tag,23)
    pm = f("e_idx","and",pm,3)
    pm = f("m","add",pm,2)
    fine = f("side","and",tag,1<<25)
    cond = f("t_finer","ne",fine,0)
    dmax = f("m1","sub",pm,1)
    if sig:
        neg = f("negative","ne",sign,0)
        dneg = g.select("dn",cond,dmax,0)
        d = g.select("d",neg,dneg,pm)
    else:
        d = g.select("d",cond,0,dmax)
    sh = f("s","add",d,K)
    step = f("step","shl",1,sh)
    half = f("half","lshr",step,1)
    bias = f("biased_residue","add",phase,half)
    if guarded:
        e = f("err_code","lshr",tag,26)
        e = f("err","shl",e,E_UNIT.bit_length()-1)
        lo = f("lo","sub",bias,e)
        mask = f("mask","sub",step,1)
        l = f("lower_fraction","and",lo,mask)
        w = f("width","shl",e,1)
        bot = f("high_fraction","add",l,w)
        g.guard(f("undecided","uge",bot,step),1)
    gh = f("anchor_hi","and",cd,(1<<17)-1)
    gh = f("anchor_carry","shl",gh,32-K)
    gl = f("anchor_lo","lshr",pd,K)
    g0 = f("anchor","or",gh,gl)
    ga = f("lin_coarse","ashr",h,K-HI_A)
    gc = f("coarse_fine_rank","add",g0,ga)
    gr = f("prediction","lshr",gc,d)
    gm = f("prediction_residue","shl",gr,sh)
    z = f("centered_residue","sub",bias,gm)
    delta = f("rank_correction","ashr",z,sh)
    ra = f("rank","add",gr,delta)
    if sig:
        dn = f("deficit_e","sub",pm,d)
        ep = f("deficit_base_exp","sub",125,dn)
        db = f("deficit_base","shl",ep,23)
        ex = f("one_exp","add",dn,23)
        one = f("one","shl",1,ex)
        dc = f("prescale","add",db,one)
        down = f("sig_neg","sub",dc,ra)
        up = f("sig_pos","add",0x3f000000,ra)
        out = g.select("out",neg,down,up)
    else:
        en = f("tanh_e","sub",pm,d)
        ep = f("base_exp","sub",126,en)
        base = f("base","shl",ep,23)
        tmag = f("tanh_mag","add",base,ra)
        out = f("out","or",tmag,sign)
    return g.finish(out)


def code(planes):
    hdr = f"#include <stdint.h>\n\nextern const uint32_t mrl_bank[3][{ROWS}];"
    comp = [hdr]
    unsafe = [hdr]
    irp = f"[{ROWS} x i32]"
    ll = [f"@mrl_bank = dso_local externally_initialized constant [3 x {irp}] [\n"+
          ",\n".join(irp+" ["+", ".join(f"i32 {v}" for v in p)+"]" for p in planes)
          +"\n], align 4"]
    for f in ("sigmoid","tanh"):
        c,ir = body(f, True)
        comp.append(c)
        ll.append(ir)
        c,_ = body(f, False)
        unsafe.append(c)
    return tuple("\n\n".join(v)+"\n" for v in (comp,ll,unsafe))
