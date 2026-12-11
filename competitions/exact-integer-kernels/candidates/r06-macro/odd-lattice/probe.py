"""Wide shared odds: seedless C and LLVM probes of a single deficit coordinate."""
from collections import Counter
from contextlib import ExitStack
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import cache
import ctypes as ct
import gzip
import importlib.util
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
PREV = HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("prior_eik_tools", PREV)
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
LO, HI = 0x3d000000, 0x40b00000  # .03125 <= z < 5.5
SIGN, MAX, B32 = 1<<31, (1<<32)-1, 1<<32
H, Q = 1<<23, 1<<33
G = ("sigmoid", "tanh")
WORDS = 6728
MODE = {"chord": (16,2), "strict": (17,3), "fence": (17,3), "union": (17,3)}


def hx(w): return f"{w:08x}"


@cache
def deficit(w):
    x=t.xrat(w)
    with localcontext(prec=60):
        q=Decimal(x.numerator)/Decimal(x.denominator)
        assert F(q)==x
        v=q.exp()
        l,h=F(v.next_minus()),F(v.next_plus())
    return 1/(1+h),1/(1+l)


def pack_grid(iv0,iv1):
    d_l,d_h=iv1[0],iv0[1]
    td=(1-2*d_h,1-2*d_l)
    assert F(1,256)<d_l<=d_h<F(1,2)
    assert F(1,128)<td[0]<=td[1]<1
    ed = t.binade(d_l), t.binade(d_h)
    et = t.binade(td[0]), t.binade(td[1])
    kd,kt=ed[0]+10,et[0]+9
    assert 2<=kd<=8 and 2<=kt<=8
    return kd,kt,(ed[0]!=ed[1] or et[0]!=et[1])


def qiv(iv,s=Q):
    return tuple(s*v for v in iv)


def rn(bounds, s):
    a,b=(round(x*s) for x in bounds)
    assert a==b
    return a


def err(bounds,a):
    return t.maxerr(bounds,a)


def generate(shape):
    rawbits, fields=MODE[shape]
    R=1<<(rawbits-1); N=2*R
    table=[]; audit=[]; cens=Counter()
    for w in range(LO,HI,N):
        l,h=deficit(w),deficit(w+N)
        kd,kt,seam=pack_grid(l,h)
        dy=t.xrat(w+1)-t.xrat(w)
        dmin,dmax=h[0],l[1]
        max_s=dmax*(1-dmax)
        # Words in this span share a physical step; HI and each power of two
        # are exact grid endpoints, not points with a mixed input step.
        assert t.xrat(w+N)-t.xrat(w)==dy*N
        if shape=="chord":
            sl=((l[0]-h[1])/N,(l[1]-h[0])/N)
            a=rn(sl, Q<<7)
            assert 0<a<1<<15 and a*(N-1)+64<B32
            # Midpoint of a provable interval for chord sag. Convexity gives
            # 0<=chord-D<=max D'' h**2/8.
            sag=max_s*(1-2*dmin)*(N*dy)**2*Q/8
            anchor=tuple(v*Q-sag/2 for v in l)
            b=rn(anchor,1)
            E=math.ceil(sag/2+N*err(sl,F(a,Q<<7))*Q+1)
            table.append((b,a | ((kd-2)<<16) | ((kt-2)<<19)))
            audit.append((E,seam,kd,kt))
            cens["nominal_rows"]+=1
            continue
        c=deficit(w+R)
        b=rn(c,Q)
        a_bounds=tuple(Q*dy*v*(1-v) for v in c)
        a=rn(a_bounds,1<<16)
        if a & 65535 == 32768:
            a+=1  # avoid the single signed-headroom endpoint, charge it
            cens["exact_half_slope_moved"]+=1
        ah=(a+32768)>>16; al=a-(ah<<16)
        assert -32768<al<32768 and abs(al)*R+32768<1<<31
        c2_bounds=(c[0]*(1-c[0])*(1-2*c[1]),c[1]*(1-c[1])*(1-2*c[0]))
        c2=rn(c2_bounds,Q*(dy*R)**2/2)
        d3=max(abs(1-6*d+6*d*d) for d in (dmin,dmax))*max_s
        third=Q*d3*(dy*R)**3/6
        E=math.ceil(third+R*err(a_bounds,F(a,1<<16)) + F(3,2)
                    + err(c2_bounds,F(c2,1)/(Q*(dy*R)**2/2))*Q*(dy*R)**2/2
                    + F(1)+c2*F(2,32768))
        # Rounding r/2 to an integer toward -inf loses at most 1 in r.
        # Cutting its square and rounding the final product adds the two
        # remaining one-sided errors total < 1 + 2*C/32768.
        assert 0<a<1<<24 and 0<c2<1<<17 and c2*32768<B32 and E<1<<15
        eside=max(a_bounds)*R+c2+4+E
        assert eside<b<B32-eside
        table.append((b, a | ((kd-2)<<24) | ((kt-2)<<27) | (int(seam)<<31),
                      c2|(E<<17)))
        audit.append((E,seam,kd,kt))
        cens["crosses_a_chart" if seam else "fixed_chart"]+=1
        if not seam:
            cens["strict_possible_error_radius_lt_1"]+=int(E<1)
            cens["fence_possible_error_diameter_lt_min_half_spacing"]+=int(2*E < 1<<(min(kd,kt)-1))
    return table,audit,dict(cens)


class K:
    SYM={"add":"+","sub":"-","and":"&","or":"|","xor":"^","mul":"*",
         "lshr":">>","shl":"<<","uge":">=","ule":"<=","ne":"!=","eq":"=="}

    def __init__(self, variant, name):
        self.variant=variant; self.name=name; self.ops=[]

    def op(self,n,op,a,b=None):
        self.ops.append((n,op,a,b))
        return n

    def text(self,dims):
        def cv(a): return f"{a}u" if isinstance(a,int) else a
        def iv(a): return str(a) if isinstance(a,int) else "%"+a
        c=[f"uint32_t {self.name}(uint32_t w) {{"]
        i=[f"define i32 @{self.name}(i32 %w) {{","entry:"]
        uses_rej=False
        ops, alive = [], set()
        conds={n for n,op,a,b in self.ops if op in ("uge","ule","ne","eq","and1")}
        for n,op,a,b in reversed(self.ops):
            if n is not None and n not in alive:
                continue
            ops.append((n,op,a,b))
            alive.update(x for x in (a,b) if isinstance(x,str))
        for n,op,a,b in reversed(ops):
            if op=="guard":
                uses_rej=True
                c.append(f"    if ({a}) return 0u;")
                i.extend((f"  br i1 %{a}, label %reject, label %{a}_ok",f"{a}_ok:"))
            elif op=="load":
                c.append(f"    uint32_t {n} = rows[{a}][{b}];")
                i.extend((f"  %{n}_ptr = getelementptr inbounds {dims}, ptr @rows, i32 0, i32 %{a}, i32 {b}",
                          f"  %{n} = load i32, ptr %{n}_ptr, align 4"))
            elif op=="asr":
                c.append(f"    uint32_t {n} = (({a} ^ 2147483648u) >> {b}) - {SIGN>>b}u;")
                i.append(f"  %{n} = ashr i32 %{a}, {b}")
            elif op=="min":
                c.append(f"    uint32_t {n} = {cv(a)} < {cv(b)} ? {cv(a)} : {cv(b)};")
                i.extend((f"  %{n}_lt = icmp ult i32 {iv(a)}, {iv(b)}",
                          f"  %{n} = select i1 %{n}_lt, i32 {iv(a)}, i32 {iv(b)}"))
            elif op=="ret":
                c.append(f"    return {cv(a)};")
                i.append(f"  ret i32 {iv(a)}")
            elif op=="split":
                assert a in conds
                c.append(f"    if ({a}) {{")
                i.extend((f"  br i1 %{a}, label %negative, label %positive","negative:"))
            elif op=="else":
                c.append("    }")
                i.append("positive:")
            elif op=="and1":
                assert a in conds and b in conds
                c.append(f"    uint32_t {n} = {a} && {b};")
                i.append(f"  %{n} = and i1 %{a}, %{b}")
            else:
                c.append(f"    uint32_t {n} = {cv(a)} {self.SYM[op]} {cv(b)};")
                cmd="icmp "+op if op in ("uge","ule","ne","eq") else op
                i.append(f"  %{n} = {cmd} i32 {iv(a)}, {iv(b)}")
        if uses_rej:
            i.extend(("reject:","  ret i32 0"))
        return "\n".join(c+["}",""]),"\n".join(i+["}",""])


def producer(k, raw_tanh):
    f=k.op; variant=k.variant; rawbits,fields=MODE[variant]
    f("mag","and","w",SIGN-1)
    # Fix mapping by subtracting distinct input bases; never illegally
    # double bits of NaNs or allow a very large positive word to wrap in range.
    f("off","sub","mag",LO - (H if raw_tanh else 0))
    f("outside","uge","off",HI-LO)
    f(None,"guard","outside")
    f("idx","lshr","off",rawbits)
    f("r0","and","off",(1<<rawbits)-1)
    f("b","load","idx",0)
    f("a","load","idx",1)
    iD,iT=(16,19) if variant=="chord" else (24,27)
    f("dl0","lshr","a",iD)
    f("tl0","lshr","a",iT)
    f("kd0","and","dl0",7)
    f("kt0","and","tl0",7)
    f("kd","add","kd0",2)
    f("kt","add","kt0",2)
    if variant=="chord":
        f("s","and","a",65535)
        f("ax","mul","s","r0")
        f("ax_b","add","ax",64)
        f("adv","lshr","ax_b",7)
        f("u","sub","b","adv")
        return
    f("invalid","uge","a",SIGN)
    f(None,"guard","invalid")
    f("cv","load","idx",2)
    f("coef","and","a",0xffffff)
    f("cr","and","cv",0x1ffff)
    f("e","lshr","cv",17)
    f("r","sub","r0",1<<(rawbits-1))
    f("a0","add","coef",32768)
    f("a1","lshr","a0",16)
    f("a_hi","shl","a1",16)
    f("a_lo","sub","coef","a_hi")
    f("d0","mul","a_lo","r")
    f("d1","add","d0",32768)
    f("d2","asr","d1",16)
    f("d3","mul","a1","r")
    f("lin","add","d2","d3")
    f("half_r","asr","r",1)
    f("sq","mul","half_r","half_r")
    f("sq_hi","lshr","sq",15)
    f("cax","mul","sq_hi","cr")
    f("cv2","lshr","cax",15)
    f("u0","sub","b","lin")
    f("u","add","u0","cv2")
    f("val_lo","sub","u","e")
    f("val_hi","add","u","e")
    if variant=="strict":
        f("bad_phase","xor","val_lo","val_hi")
        f("across","uge","bad_phase",2)
        f(None,"guard","across")
        return
    f("ks","min","kd","kt")
    f("kmin","sub","ks",1)
    f("left","lshr","val_lo","kmin")
    f("right","lshr","val_hi","kmin")
    f("cuts","sub","right","left")
    if variant=="fence":
        f("multiple","ne","cuts",0)
        f(None,"guard","multiple")
        return
    # Different representation: identify actual midpoint membership, not
    # exact quantization to an (overly fine) round-to-odd grid.
    f("many","uge","cuts",2)
    f(None,"guard","many")
    f("m0","shl","right","kmin")
    f("n_m0","sub",0,"m0")
    f("onebit","and","m0","n_m0")
    f("ds","sub","kd",1)
    f("ts","sub","kt",1)
    f("dm","shl",1,"ds")
    f("tm","shl",1,"ts")
    f("d_t_bits","or","dm","tm")
    f("all_mids","or","d_t_bits",256)
    f("could_cross","and","onebit","all_mids")
    f("hit_mid","ne","could_cross",0)
    f("did_cross","ne","cuts",0)
    f("maybe_false","and1","hit_mid","did_cross")
    f(None,"guard","maybe_false")


def project(k, lane, tail=""):
    def f(n,op,a,b=None):
        return k.op(n+tail if n else n,op,a,b)
    odd=f("odd","or","u",1)
    if lane=="sigp":
        s=f("bias_add","add",odd,256)
        rk=f("rk","lshr",s,9)
        out=f("out","sub",0x3f800000,rk)
    else:
        is_t=lane=="tanh"
        q="kt" if is_t else "kd"
        up=f("vu","sub",0,odd) if is_t else odd
        shift=f("halfshift","sub",q,1)
        half=f("half","shl",1,shift)
        biased=f("biased","add",up,half)
        rk=f("rk","lshr",biased,q)
        base0=f("base0","add",q,117 if is_t else 116)
        base=f("base","shl",base0,23)
        v=f("v","add",base,rk)
        if is_t:
            sign=f("sign","and","w",SIGN)
            out=f("out","or",v,sign)
        else: out=v
    f(None,"ret",out)


def generate_source(variant, table):
    n, nc=len(table),len(table[0])
    dim=f"[{n} x [{nc} x i32]]"; row=f"[{nc} x i32]"
    c=[f"static const uint32_t rows[{n}][{nc}] = {{\n"+
       "\n".join("    {"+", ".join(f"{v}u" for v in r)+"}," for r in table)+"\n};\n"]
    ir=[f"@rows = internal unnamed_addr constant {dim} [\n"+
        ",\n".join(row+" ["+", ".join(f"i32 {v}" for v in r)+"]" for r in table)+"\n], align 4\n"]
    for lane in G:
        cell=K(variant,lane)
        producer(cell,lane=="tanh")
        if lane=="sigmoid":
            q=cell.op("is_negative","uge","w",SIGN)
            cell.op(None,"split",q)
            project(cell,"sign","_n")
            cell.op(None,"else",None)
            project(cell,"sigp","_p")
        else:
            project(cell,lane)
        cs,irs=cell.text(dim)
        c.append(cs); ir.append(irs)
    return "\n".join(c),"\n".join(ir)
