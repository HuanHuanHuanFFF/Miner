"""Complete seedless tiles, integer RNE materialization, and actual ISA replay."""
from collections import Counter
from contextlib import ExitStack
from fractions import Fraction as F
import gzip
import json
import math
import os
from pathlib import Path
import platform
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from common import HERE, LANES, SHA, W, oracle, dense, cohort_base, tools, PREV
from solver import solve, verify_cut

LOGN=13
N=1<<LOGN
BASE_OFF=0x150000
TILES=4
SIGN=1<<31
MASK=(1<<32)-1
PHASE=8
FN=("sigmoid","tanh","exp")
MODE={2:(-2,0),3:(-2,0,2)}


def mono(lane): return -1 if lane in (1,4) else 1
def fn_of(lane): return "sigmoid" if lane in (0,1) else "tanh" if lane==2 else "exp"
def hx(x): return f"{x:08x}"
def raw_of(lane,w): return w|(SIGN if mono(lane)<0 else 0)


def integer_row(ans, base, degree):
    assert ans["kind"]=="feasible"
    epsilon=ans["exact_radius"]
    margin=F(1,2)-epsilon
    assert margin>0
    q=PHASE
    while (1<<q)*margin <= degree+F(degree+1,2):
        q+=1
    assert q<31
    norm=[F(a*N**i,ans["denom"]) for i,a in enumerate(ans["coeff"])]
    coarse=round(norm[1]*(1<<PHASE)/N)
    assert 0<=coarse<1<<16
    vals=[round(v*(1<<q)) for v in norm]
    vals[1]-=(coarse*N)<<(q-PHASE)
    bound=[abs(vals[-1])]
    for v in vals[-2::-1]:
        # floor(v*t/8192) has absolute value <= |v| because 0<=t<8192.
        bound.append(abs(v)+bound[-1])
    assert all(-SIGN<d<SIGN for d in vals)
    assert bound[-1]+(1<<q)+(1<<(q-1))<SIGN
    assert coarse*(N-1)<1<<32
    return (base,(q<<16)|coarse,*vals),bound


def simulate(row,t):
    base,tag,*coef=row
    q=tag>>16
    wave=(tag&65535)*t
    v=coef[-1]
    for a in coef[-2::-1]:
        v=a+(v*t>>LOGN)
    v+=((wave&255)<<(q-PHASE))+(1<<(q-1))
    return (wave>>PHASE)+(v>>q)


class K:
    opmap={"shl":"<<","lshr":">>","add":"+","sub":"-","and":"&","or":"|",
           "mul":"*","xor":"^","uge":">=","ne":"!="}
    def __init__(self,name): self.name=name;self.ops=[]
    def op(self,n,op,a,b=None):
        self.ops.append((n,op,a,b));return n
    def step(self,name,val,res,direct):
        if direct:
            v=self.op(name+"p","mul",val,res)
            return self.op(name,"asr",v,LOGN)
        h=self.op(name+"h","asr",val,LOGN)
        l=self.op(name+"l","and",val,N-1)
        p=self.op(name+"p","mul",h,res)
        o=self.op(name+"o","mul",l,res)
        q=self.op(name+"q","lshr",o,LOGN)
        return self.op(name,"add",p,q)
    def text(self,form):
        def cv(a): return f"{a}u" if isinstance(a,int) else a
        def iv(a): return str(a) if isinstance(a,int) else "%"+a
        c=[f"uint32_t {self.name}(uint32_t w) {{"]
        ir=[f"define dso_local i32 @{self.name}(i32 %w) {{","entry:"]
        for n,k,a,b in self.ops:
            if k=="guard":
                c.append(f"    if ({a}) return 0u;")
                ir.extend((f"  br i1 %{a}, label %miss, label %{a}_ok",f"{a}_ok:"))
            elif k=="asr":
                c.append(f"    uint32_t {n} = (({cv(a)}^2147483648u)>>{cv(b)})-(2147483648u>>{cv(b)});")
                ir.append(f"  %{n} = ashr i32 {iv(a)}, {iv(b)}")
            elif k=="load":
                c.append(f"    uint32_t {n}=rows[{cv(a)}][{cv(b)}];")
                ir.extend((f"  %{n}_p=getelementptr inbounds {form}, ptr @rows, i32 0, i32 {iv(a)}, i32 {b}",
                           f"  %{n}=load i32, ptr %{n}_p, align 4"))
            elif k=="ret":
                c.append(f"    return {a};")
                ir.append(f"  ret i32 %{a}")
            else:
                c.append(f"    uint32_t {n}={cv(a)} {self.opmap[k]} {cv(b)};")
                op=f"icmp {k}" if k in ("uge","ne") else k
                ir.append(f"  %{n}={op} i32 {iv(a)}, {iv(b)}")
        return "\n".join(c+["}",""]),"\n".join(ir+["miss:","  ret i32 0","}",""])


def core(fn, form, degree, direct):
    e=MODE[degree]; per=TILES*len(e)
    k=K("rp_"+fn); f=k.op
    f("m","and","w",SIGN-1)
    f("raw_e","lshr","m",23)
    f("rel_e","sub","raw_e",125)
    f("too_e","uge","rel_e",e[-1]-e[0]+1)
    f(None,"guard","too_e")
    f("wrong_e","and","rel_e",1)
    f("hole","ne","wrong_e",0)
    f(None,"guard","hole")
    f("man","and","m",W-1)
    f("off","sub","man",BASE_OFF)
    f("too_off","uge","off",N*TILES)
    f(None,"guard","too_off")
    f("eb","shl","rel_e",1)
    f("tb","lshr","off",LOGN)
    f("ix","add","eb","tb")
    f("res","and","off",N-1)
    if fn=="tanh":
        f("j","add","ix",2*per)
    else:
        f("sign","lshr","w",31)
        f("shift","mul","sign",per)
        f("ix2","add","ix","shift")
        f("j","add","ix2",0 if fn=="sigmoid" else 3*per)
    f("y","load","j",0)
    f("meta","load","j",1)
    f("q","lshr","meta",16)
    f("g","and","meta",65535)
    f("G","mul","g","res")
    f("Ai","load","j",2)
    f("Bi","load","j",3)
    f("Ci","load","j",4)
    if degree==3:
        f("Di","load","j",5)
        dd=k.step("d_term","Di","res",direct[0])
        v=f("Ceff","add","Ci",dd)
    else:
        v="Ci"
    v=k.step("curv",v,"res",direct[degree-2])
    v=f("Beff","add","Bi",v)
    v=k.step("del",v,"res",direct[degree-1])
    f("z","add","Ai",v)
    f("ph0","and","G",255)
    f("phq","sub","q",PHASE)
    f("ph","shl","ph0","phq")
    f("midq","sub","q",1)
    f("bias","shl",1,"midq")
    f("bias2","add","bias","ph")
    f("r0","add","z","bias2")
    f("res_word","asr","r0","q")
    f("h","lshr","G",PHASE)
    f("gain","add","res_word","h")
    if fn=="tanh":
        f("ym","add","y","gain")
        f("keep_sign","and","w",SIGN)
        f("answer","or","ym","keep_sign")
    else:
        f("sm","sub",0,"sign")
        f("fl","xor","gain","sm")
        f("ga","sub","fl","sm")
        f("answer","add","y","ga")
    f(None,"ret","answer")
    return k.text(form)


def emit(rows,degree,direct):
    n,len_row=len(rows),len(rows[0])
    ll_row=f"[{len_row} x i32]"
    form=f"[{n} x {ll_row}]"
    c=[f"static const uint32_t rows[{n}][{len_row}] = {{\n"+
         "\n".join("    {"+", ".join(f"{v&MASK}u" for v in row)+"}," for row in rows)+"\n};\n"]
    ir=[f"@rows=internal unnamed_addr constant {form} [\n"+
        ",\n".join(ll_row+" ["+", ".join(f"i32 {v&MASK}" for v in row)+"]" for row in rows)+"\n], align 4"]
    for fn in FN:
        a,b=core(fn,form,degree,direct)
        c.append(a);ir.append(b)
    return "\n".join(c),"\n".join(ir)


def original_traces():
    raw=tools.HISTORY.read_bytes()
    assert SHA(raw)==tools.HASH["history"]
    lanes={(a,f):{} for a in tools.ARCH for f in FN}
    for l in gzip.decompress(raw).splitlines():
        a,f,w,v,c=json.loads(l)
        lanes[a,f][int(w,16)]=(int(v,16),c["50"])
    assert all(len(z)==6728 for z in lanes.values())
    return lanes


def weight(fn,w):
    if fn!="exp":return tools.weight(w)
    e=(w>>23)&255
    n=64 if 96<=e<=134 else 4
    k=(w&(W-1))//(W//n)
    if e in (0,255): p=0.
    else:
        s=math.ldexp(1.,e-127)/(math.sqrt(2)*3)
        p=(.9 if w&SIGN else .1)*(math.erfc(s*(1+k/n))-math.erfc(s*(1+(k+1)/n)))
    return (p,1/(78*n) if 96<=e<=134 else 0,1/(512*n))


def ratio_proxy(old, hits, target):
    foot=json.loads((HERE.parent/"footprint-budget/result.json").read_bytes())
    size=foot["base_total_linked_bytes"]
    log_free=log_gift=log_paid=0.
    ledger={}
    for (a,f),d in old.items():
        cap=target[a]["body"][f]["min"]
        x,y,z,paid=([0.]*3 for _ in range(4))
        for w,(_,k) in d.items():
            new=hits[a,f].get(w,k)
            central=-5<=((w>>23)&255)-127<=2
            for j,p in enumerate(weight(f,w)):
                x[j]+=k*p
                y[j]+=min(k,new)*p
                z[j]+=(min(k,cap) if central else k)*p
                paid[j]+=(cap if central else k+2)*p
        logs=[sum(p*math.log(b/c) for p,b,c in zip((.55,.30,.05),t,x)) for t in (y,z,paid)]
        log_free+=logs[0]; log_gift+=logs[1]; log_paid+=logs[2]
        ledger[f"{a}/{f}"]={"projected_#50":x,"optimistic_broad_instruction_count":cap,
                             "same_word_hits":len(hits[a,f])}
    z={}
    for n in (4096,8192,12288,16384,65536):
        mult=(1+n/65536)**.5*math.prod(1+size[a]/65536 for a in size)**(-.25)
        z[n]={"free_choice_on_actual_tiles":mult*math.exp(log_free/6),
              "if_lowest_observed_complete_hit_holds_everywhere_e_neg5_to_2_free_choice":mult*math.exp(log_gift/6),
              "same_gift_charge_all_calls_and_outside_2":mult*math.exp(log_paid/6)}
    return {"scope":"not official S; Hard fixed; assumes full-link bytes not additive; "
            "gifts other paths/closure at #50 costs; extrapolating only as explicit hypotheticals",
            "free_actual_tiles_instruction_ratio":math.exp(log_free/6),"per_lane":ledger,
            "full_linked_footprint_scenarios":z}


def main():
    start=tools.stamp()
    r={"start":start,"seed":None,"kit":"5a32428ad4aa23bce737d50a738ace24ddeeed2e",
       "history_commit":"c7c132f4513e9b87575578536242d787c9d26813",
       "template_sha256":tools.HASH["template.c"],"history_gzip_sha256":tools.HASH["history"],
       "host":{"python":sys.version,"platform":platform.platform(),"cpu":os.getenv("PROCESSOR_IDENTIFIER"),
               "gcc":sp.check_output([os.environ.get("CC","gcc"),"--version"],text=True).splitlines()[0]},
       "settings":{"N":N,"tiles_per_cohort":TILES,"raw_mantissa_start":hx(BASE_OFF),
                   "exponents_per_degree":MODE},
       "source_sha256":{p:SHA((HERE/p).read_bytes()) for p in ("tiles.py","solver.py","oracle.c","common.py")},
       "trace_dependency_sha256":SHA(tools.TRACE.read_bytes()),"variants":{}}
    old=original_traces()
    abi=tools.load_isa()
    r["llvm"]=abi.llvm.llvm_version_info
    tr=[]
    with TemporaryDirectory(prefix=".rp-tiles-",dir=HERE) as td, ExitStack() as s:
        work=Path(td)
        lib=oracle(work);s.callback(tools.release,lib)
        cached={}
        for p, exps in MODE.items():
            direct=[True]*p
            rows,receipt_data=[],[]
            for lane in range(5):
                for e in exps:
                    for j in range(TILES):
                        w=cohort_base(e)+BASE_OFF+j*N
                        if (lane,w) not in cached:
                            cached[lane,w]=dense(lib,lane,w,N)
                        want=cached[lane,w]
                        y=[mono(lane)*(v-want[0]) for v in want]
                        proof=solve(range(N),y,p)
                        if proof["kind"]!="feasible":
                            if proof["kind"]=="cut": verify_cut(proof["witness"],p)
                            receipt_data.append({"key":[LANES[lane],e,j],"base":hx(w),"failure":{
                                a:str(z) if isinstance(z,F) else z for a,z in proof.items()}})
                            continue
                        fields,mx=integer_row(proof,want[0],p)
                        for i,v in enumerate(mx[:p]):direct[i]&=v*(N-1)<SIGN
                        for t,x in enumerate(want):
                            assert fields[0]+mono(lane)*simulate(fields,t)==x
                        rows.append(fields)
                        receipt_data.append({"key":[LANES[lane],e,j],"base":hx(w),"row":fields,
                             "independent_exact_c_le_sha256":SHA(struct.pack(f"<{N}I",*want)),
                             "minimax_radius":str(proof["exact_radius"]),"iterations":proof["exchanges"],
                             "max_residual_offset":proof["max_off"],"real_num_coeffs":proof["coeff"],
                             "real_denom":proof["denom"],"integer_stage_absolute_bounds":mx})
            result={"solves":receipt_data,"total_complete_tiles":len(rows),
                    "expected_tiles":5*len(exps)*TILES}
            r["variants"][str(p)]=result
            if len(rows)!=5*len(exps)*TILES:
                print(f"degree {p}: rejected fixed set with {len(rows)} of {result['expected_tiles']} convex tiles",flush=True)
                continue
            c,ir=emit(rows,p,direct)
            f_c=HERE/f"d{p}.c"; f_c.write_bytes(c.encode("ascii"))
            result.update({"table_bytes":len(rows)*len(rows[0])*4,
                           "c_sha256":SHA(f_c.read_bytes()),"IR_sha256":SHA(ir.encode("ascii")),
                           "verified_one_low_mul_per_Horner_stage_where_true":direct,
                           "body_results_zero_fallback_required_on_all_certified_words":True})
            test=tools.compile_dll(work,f_c,f"d{p}",True);s.callback(tools.release,test)
            ref_tn=tools.unary(lib,"eik_tanh")
            native={f:tools.unary(test,"rp_"+f) for f in FN}
            grid={f:set() for f in FN}
            nc=0
            for lane in range(5):
                for e in exps:
                    for j in range(TILES):
                        w0=cohort_base(e)+BASE_OFF+j*N
                        y=cached[lane,w0];f=fn_of(lane)
                        for t,v in enumerate(y):
                            w=raw_of(lane,w0+t)
                            assert native[f](w)==v,(p,f,hx(w),hx(v),hx(native[f](w)))
                            nc+=1
                            if lane==2:
                                wn=w|SIGN
                                assert ref_tn(wn)==v|SIGN and native[f](wn)==v|SIGN
                                nc+=1
                        for local in range(0,N,64):
                            for off in (0,(local*977//64+503)&63,63):
                                w=raw_of(lane,w0+local+off)
                                grid[f].add(w)
                                if lane==2:grid[f].add(w|SIGN)
            result["host_Fn_words_independent_compare_all"]=nc
            targets={}; hits={}
            for a in tools.ARCH:
                obj,asm=tools.target_obj(abi,ir,a)
                bs=asm.encode("ascii")
                (HERE/f"d{p}-{a}.s").write_bytes(bs)
                counts={}; refusals={}
                for f in FN:
                    pc,mp,sizes,rel=abi.image(obj,"rp_"+f)
                    call=getattr(abi,tools.ARCH[a][3])
                    yes,no=Counter(),Counter()
                    hits[a,f]={}
                    for w in sorted(grid[f]|old[a,f].keys()):
                        want=native[f](w)
                        x,n=call(pc,mp,w)
                        assert x==want,(p,a,f,hx(w),hx(x),hx(want))
                        prev=old[a,f].get(w)
                        if x:
                            yes[n]+=1
                            if prev:
                                assert prev[0]==x
                                hits[a,f][w]=n
                        else: no[n]+=1
                        tr.append([p,a,f,hx(w),hx(x),n,None if prev is None else prev[1]])
                    counts[f]=tools.slim_hist(yes)
                    refusals[f]=tools.slim_hist(no)
                targets[a]={"ELF_sha256":SHA(obj),"assembly_sha256":SHA(bs),"sizes":sizes,
                            "body":counts,"out":refusals,"relocations":rel}
            result["targets"]=targets
            result["whole_link_budget_model"]=ratio_proxy(old,hits,targets)
            print(f"degree {p}: {len(rows)} complete tiles, {nc} exact-c pairs; "
                  f"regular body {[[(t['body'][f]['min'],t['body'][f]['max']) for f in FN] for t in targets.values()]}",
                  flush=True)
    raw=b"".join(json.dumps(x,separators=(",",":")).encode()+b"\n" for x in tr)
    compressed=gzip.compress(raw,mtime=0)
    (HERE/"tile-isa.jsonl.gz").write_bytes(compressed)
    r["trace"]={"n":len(tr),"raw_sha256":SHA(raw),"gzip_sha256":SHA(compressed)}
    r["end"]=tools.stamp()
    (HERE/"tiles.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))


if __name__=="__main__":
    main()
