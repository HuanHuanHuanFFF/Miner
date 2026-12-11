"""Both C and LLVM from one declarative uint32 operation graph."""
from common import SIGN, M, LO, HI, LN, B, JBITS, STEP, E


def body(guard=True):
    name = "exp_with_prefix" if guard else "exp_without_guard"
    C = [f"uint32_t {name}(uint32_t w, uint32_t prefix)", "{"]
    ir = [f"define dso_local i32 @{name}(i32 %w, i32 %prefix) {{","entry:"]
    exits = {}
    ops = {"add":"+","sub":"-","and":"&","xor":"^","or":"|","uge":">=",
           "eq":"==","lshr":">>","shl":"<<","mul":"*"}
    cv = lambda x: f"{x%M}u" if isinstance(x,int) else x
    iv = lambda x: str(x%M) if isinstance(x,int) else "%"+x

    def f(v, op, a, b):
        x,y = cv(a),cv(b)
        if op=="ashr":
            ex = f"(({x} ^ 0x80000000u) >> {y}) - (0x80000000u >> {y})"
        else:
            ex = f"{x} {ops[op]} {y}"
        C.append(f"    uint32_t {v} = {ex};")
        op = f"icmp {op}" if op in ("eq","uge") else op
        ir.append(f"  %{v} = {op} i32 {iv(a)}, {iv(b)}")
        return v

    def bail(cond,n):
        exits[n] = f"bail_{n}"
        C.append(f"    if ({cond}) return {n}u;")
        ir.extend((f"  br i1 %{cond}, label %{exits[n]}, label %{cond}_ok",f"{cond}_ok:"))

    mag = f("mag","and","w",SIGN-1)
    off = f("off","sub",mag,LO)
    bail(f("outside","uge",off,HI-LO),0)
    scale = f("e","lshr",off,23)
    shift = f("shift","add",scale,3)
    man = f("man","and",off,(1<<23)-1)
    sig = f("sig","or",man,1<<23)
    xmag = f("xmag","shl",sig,shift)
    sm = f("sm","ashr","w",31)
    v = f("sign_x","xor",xmag,sm)
    X = f("x","sub",v,sm)
    eb = f("eb","lshr","prefix",JBITS)
    n = f("n","sub",eb,127)
    J = f("j","and","prefix",B-1)
    C.append(f"    uint32_t log_j = output_log[{J}];")
    ir.extend((f"  %p = getelementptr inbounds [{B} x i32], ptr @output_log, i32 0, i32 %{J}",
               "  %log_j = load i32, ptr %p, align 4"))
    nl = f("n_log","mul",n,LN)
    a = f("to_binade","sub",X,nl)
    r = f("offset","sub",a,"log_j")
    r = f("r","add",r,2)
    v = f("short_r","lshr",r,6)
    s = f("square","mul",v,v)
    s = f("second","lshr",s,20)
    q = f("exp0","add",r,s)
    q = f("exp_hi","add",q,2)
    mant = f("y0_grid","or",J,B)
    v = f("prod","mul",mant,q)
    u = f("upper","add",v,STEP//2)
    if guard:
        u0 = f("phase_bits","and",u,STEP-E)
        bail(f("uncertain","eq",u0,0),1)
    a = f("word_anchor","shl","prefix",23-JBITS)
    k = f("local_rank","lshr",u,STEP.bit_length()-1)
    out = f("answer","add",a,k)
    C += [f"    return {out};","}"]
    ir += [f"  ret i32 %{out}"]
    for n,label in exits.items():
        ir += [label+":",f"  ret i32 {n}"]
    return "\n".join(C)+"\n","\n".join(ir+["}"])+"\n"


def outputs(tab):
    hdr = f"#include <stdint.h>\n\nextern const uint32_t output_log[{B}];\n\n"
    c, ir = body()
    data = [f"#include <stdint.h>\n\nconst uint32_t output_log[{B}] = {{"]
    data += ["    "+", ".join(f"{k}u" for k in tab[j:j+8])+"," for j in range(0,B,8)]
    defn = f"@output_log = dso_local externally_initialized constant [{B} x i32] [" + \
           ", ".join(f"i32 {z}" for z in tab) + "], align 4\n\n"
    return {"probe.c":hdr+c, "probe.ll":defn+ir, "log-table.c":"\n".join(data+["};",""]),
            "unguarded.c":hdr+body(False)[0]}
