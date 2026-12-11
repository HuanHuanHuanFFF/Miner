"""One paid raw-input pair producer. There is intentionally no quotient here."""
import json
from common import HERE,SHA,LO,HI,FN,S,SIGN


def shape():
    b=(HERE/"screen.json").read_bytes()
    z=json.loads(b)
    for f,s in z["sources_sha256"].items():
        assert SHA((HERE/f).read_bytes())==s
    opt=z["core_geometry"]["fixed_core_layout"]
    assert opt["max_degree"]==9
    return opt,SHA(b)


class Emitter:
    signs={"add":"+","sub":"-","mul":"*","shl":"<<","lshr":">>","and":"&","or":"|"}

    def __init__(self,fn):
        self.c=[f"uint64_t pair_{fn}(uint32_t w)", "{"]
        self.rv=[f"define dso_local i64 @pair_{fn}(i32 %w) {{","entry:"]
        self.arm=self.rv.copy()

    def f(self,n,op,a,b,portable=True):
        cs=lambda x:f"{x}u" if isinstance(x,int) else x
        ir=lambda x:str(x) if isinstance(x,int) else "%"+x
        if op=="high":
            if a==b:
                x=self.f(n+"_a","lshr",a,16,False)
                y=self.f(n+"_b","and",a,65535,False)
                p=self.f(n+"_p","mul",x,y,False)
                l=self.f(n+"_l","mul",y,y,False)
                lh=self.f(n+"_lh","lshr",l,16,False)
                ph=self.f(n+"_ph","lshr",p,16,False)
                pl=self.f(n+"_pl","and",p,65535,False)
                g=self.f(n+"_g","shl",pl,1,False)
                po=self.f(n+"_po","add",lh,g,False)
                cc=self.f(n+"_c","lshr",po,16,False)
                hh=self.f(n+"_hh","mul",x,x,False)
                h2=self.f(n+"_h2","shl",ph,1,False)
                mid=self.f(n+"_sum","add",hh,h2,False)
                self.f(n,"add",mid,cc,False)
            else:
                ah=self.f(n+"_ah","lshr",a,16,False)
                al=self.f(n+"_al","and",a,65535,False)
                bh=self.f(n+"_bh","lshr",b,16,False)
                bl=self.f(n+"_bl","and",b,65535,False)
                lo=self.f(n+"_lo","mul",al,bl,False)
                c0=self.f(n+"_c0","lshr",lo,16,False)
                x0=self.f(n+"_x0","mul",ah,bl,False)
                x1=self.f(n+"_x1","add",x0,c0,False)
                xl=self.f(n+"_xl","and",x1,65535,False)
                xh=self.f(n+"_xh","lshr",x1,16,False)
                y0=self.f(n+"_y0","mul",al,bh,False)
                y1=self.f(n+"_y1","add",y0,xl,False)
                yh=self.f(n+"_yh","lshr",y1,16,False)
                h0=self.f(n+"_h0","mul",ah,bh,False)
                h1=self.f(n+"_h1","add",h0,xh,False)
                self.f(n,"add",h1,yh,False)
            self.rv += [f"  %{n}_a64 = zext i32 {ir(a)} to i64",f"  %{n}_b64 = zext i32 {ir(b)} to i64",
                        f"  %{n}_prod = mul i64 %{n}_a64, %{n}_b64",
                        f"  %{n}_hi = lshr i64 %{n}_prod, 32",f"  %{n} = trunc i64 %{n}_hi to i32"]
        else:
            self.c.append(f"    uint32_t {n} = {cs(a)} {self.signs[op]} {cs(b)};")
            line=f"  %{n} = {op} i32 {ir(a)}, {ir(b)}"
            if portable:self.rv.append(line)
            self.arm.append(line)
        return n


def emit_one(fn,co):
    k=Emitter(fn);f=k.f
    w=f("mag","and","w",SIGN-1)
    off=f("off","sub",w,LO[fn])
    k.c.append(f"    if (off >= {HI[fn]-LO[fn]}u) return UINT64_C(0);")
    for code in (k.rv,k.arm):
        code.extend((f"  %outside = icmp uge i32 %off, {HI[fn]-LO[fn]}",
                     "  br i1 %outside, label %miss, label %body","body:"))
    shift=f("e","lshr",off,23)
    shift=f("shift","add",shift,1)
    man=f("man","and",off,(1<<23)-1)
    sig=f("sig","or",man,1<<23)
    v=f("v","shl",sig,shift)
    u=f("V","high",v,v)
    values={}
    for name,j in (("E","e_"),("D","d_")):
        p=co[name]["Q32"]
        acc=p[-1]
        for i,q in reversed(list(enumerate(p[:-1]))):
            acc=f(j+"mul"+str(i),"high",acc,u)
            acc=f(j+"sum"+str(i),"add",acc,q)
        values[name]=acc
    p=f("p_half","high",values["E"],v)
    p=f("p","shl",p,1)
    q=values["D"]
    k.c.extend((f"    return ((uint64_t){q} << 32) | (uint64_t){p};","}"))
    for code in (k.rv,k.arm):
        code.extend((f"  %lo = zext i32 %{p} to i64", f"  %hi = zext i32 %{q} to i64",
                     "  %hiword = shl i64 %hi, 32","  %pair = or i64 %lo, %hiword","  ret i64 %pair",
                     "miss:","  ret i64 0","}"))
    return tuple("\n".join(x)+"\n" for x in (k.c,k.rv,k.arm))


def make():
    layout,sha=shape()
    C,R,A=['#include <stdint.h>\n'],[],[]
    for fn in FN:
        x,y,z=emit_one(fn,layout["Q32_polynomials"])
        C.append(x);R.append(y);A.append(z)
    return {"producer.c":"\n".join(C).encode("ascii"),
            "producer-rv32im.ll":"\n".join(R).encode("ascii"),
            "producer-thumbv6m.ll":"\n".join(A).encode("ascii")},sha


if __name__=="__main__":
    files,sha=make()
    for n,b in files.items():
        (HERE/n).write_bytes(b)
    (HERE/"emit.json").write_bytes((json.dumps({"screen_sha256":sha,
        "emitter_sha256":SHA((HERE/"emit.py").read_bytes()),"outputs_sha256":{n:SHA(b) for n,b in files.items()}},
        indent=2)+"\n").encode("ascii"))
