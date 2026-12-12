"""Dense signed-prefix transpose, reusing the same naturally generated cubic."""
import ctypes as ct,_ctypes,os,subprocess,tempfile
from pathlib import Path
from hashlib import sha256
from importlib import util
from collections import Counter,defaultdict
import struct,json,sys

HERE=Path(__file__).resolve().parent
PINS={"policy-root/tree.py":"01e810dcc4400f5c334577d7a4baf752a18b09587ab1ac939fa5654cb42724b2",
      "cubic-fork/synth.py":"f8b1feef35f8fa2dbf772bea0acf929b4e90270135b878b197d303e93d73d588",
      "cubic-fork/machine.py":"e99ebfebb5f564a8365a85ffd0dd1463b60c5f603f3568fbc61b6688707e6aea",
      "cubic-fork/core.c":"5e7ce86b56a698adf3ee22a8ce05ba76547d0904a2e9d3e8b93eaef1ff31c2ed"}
def sha(data):
    return sha256(data).hexdigest()

def save(name,data):
    f=HERE/name
    if "--emit" in sys.argv:
        f.write_bytes(data)
    else:
        assert f.read_bytes()==data
    return sha(data)

def load(name):
    p=HERE.parent/name
    assert sha(p.read_bytes())==PINS[name]
    if p.suffix==".c":
        return p.read_text()
    spec=util.spec_from_file_location(p.stem,p)
    m=util.module_from_spec(spec)
    sys.modules[p.stem]=m
    spec.loader.exec_module(m)
    return m

t=load("policy-root/tree.py")
t.ref.HERE=HERE
syn=load("cubic-fork/synth.py")
parent=load("cubic-fork/machine.py")
old=load("cubic-fork/core.c")
BASE,S,M=syn.BASE,syn.S,syn.M
FN,ARCH=syn.FN,syn.ARCH
U=S*2
MODES=("original","index","offset")

def design():
    bank,src,cert=syn.build()
    assert cert["max_live_micro"]<128000000
    prior=list(struct.iter_unpack("<IIIi",bank))
    cells=[]
    for f in range(3):
        for i in range(192):
            for sign in range(2):
                a,b,h,c=prior[192*min(4,2*f+sign)+i]
                if f==2 and sign:
                    b=(b-a*S)%U
                    h=(h+S)%U
                cells.append((a,b,h,c))
    raw=b"".join(struct.pack("<IIIi",*row) for row in cells)
    for p in range(1<<15):
        k=p*262152%U
        a,s=p%16384,p//16384
        assert k>>17==2*a+s
        assert (k<384<<17)==(a<192)
        if a<192:
            assert k>>15==4*(2*a+s)
    return bank,src,raw,cert

def body(mode):
    if mode=="original":
        return old.split("/* TABLE */")[1].replace("fork_eval","baseline")
    j="4u*(key>>17)" if mode=="index" else "(key>>15)"
    return f"""
static uint32_t {mode}_eval(uint32_t w,uint32_t f)
{{
    uint32_t key=((w-{BASE}u)>>17)*262152u;
    if(key>=50331648u) return 0;
    const uint32_t *r=packed+f*1536u+{j};
    int32_t t=(int32_t)(w&131071u)-65536;
    int32_t u=(int32_t)(r[0]*w+r[1]);
    int32_t v=((u>>13)*t)>>15;
    int32_t c=(int32_t)r[3];
    int32_t n=(c+(int16_t)c*t)>>16;
    int32_t p=u+((v*n)>>10);
    if(!(p&0x700)) return 0;
    return r[2]+(uint32_t)(p>>11);
}}
"""

def cgen(mode,src,raw,wrap=False):
    out=""
    if mode=="original":
        out=old.split("/* TABLE */")[0]+src.decode()
    elif mode=="index" or not wrap:
        out="static const uint32_t packed[]={\n"
        out+="".join("    "+",".join(f"{x}u" for x in row)+",\n" for row in struct.iter_unpack("<4I",raw))
        out+="};\n"
    out+=body(mode)
    sym="baseline" if mode=="original" else mode+"_eval"
    for i,name in enumerate(FN):
        if wrap:
            out+=f"uint32_t {mode}_{name}(uint32_t w){{return {sym}(w,{i}u);}}\n"
        else:
            out+=f"""static uint32_t slow_{name}(uint32_t);
uint32_t eik_{name}(uint32_t w) {{
    uint32_t y={sym}(w,{i}u);
    return y?y:slow_{name}(w);
}}
"""
    return out.encode()

def companion(mode,bank,raw):
    if mode=="original":
        return parent.ir(bank)
    init=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",raw))
    ir=f"@bank = internal constant [4608 x i32] [{init}], align 4\n"
    ix="%j = lshr i32 %key, 17\n  %at = shl i32 %j, 2" if mode=="index" else "%at = lshr i32 %key, 15"
    for f,name in enumerate(FN):
        ir+=f"""define dso_local i32 @{name}_p(i32 %w) nounwind {{
entry:
  %q = sub i32 %w, {BASE}
  %prefix = lshr i32 %q, 17
  %key = mul i32 %prefix, 262152
  %ok = icmp ult i32 %key, 50331648
  br i1 %ok, label %body, label %out
body:
  {ix}
  %off = add i32 %at, {1536*f}
"""
        text=parent.ir(bank).split(f"define dso_local i32 @{name}_p")[1].split("  %r = getelementptr",1)[1]
        text=text.split("  %sign = and")[0]
        ir+="  %r = getelementptr"+text.replace("%A, %x","%A, %w")+"  ret i32 %res\nout:\n  ret i32 0\n}\n"
    return ir

def volume():
    return b"""
uint32_t census(uint32_t *buf) {
    for(uint32_t f=0;f<3;++f) {
        for(uint32_t j=0;j<384;++j) {
            uint32_t w=0x3e800000u+((j&1u)<<31)+((j>>1)<<17),count=0;
            for(uint32_t k=0;k<131072;++k)
                count+=offset_eval(w+k,f)!=0;
            buf[f*384u+j]=count;
        }
    }
    return 1;
}
"""

def native(dev,src,raw):
    tu=b"\n".join(cgen(mode,src,raw,True) for mode in MODES)+volume()
    tests=[]
    with tempfile.TemporaryDirectory(dir=HERE) as tmp,t.ref.oracle() as oracle:
        p=Path(tmp)
        (p/"candidate.c").write_bytes(tu)
        dll=p/"host.dll"
        subprocess.run(["gcc","-std=c11","-O2","-ffreestanding","-fno-builtin","-fPIC",
                        "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-shared",
                        "-include",str(t.ref.KIT/"eik.h"),"candidate.c","-o",str(dll)],
                        cwd=p,check=True,timeout=22,env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        lib=ct.CDLL(str(dll))
        try:
            hits=(ct.c_uint32*1152)()
            assert lib.census(hits)==1
            density=bytes(hits)
            for f,name in enumerate(FN):
                calls=[getattr(lib,mode+"_"+name) for mode in MODES]
                for fn in calls:
                    fn.restype,fn.argtypes=ct.c_uint32,[ct.c_uint32]
                words=set(dev[name])
                for sign in (0,S):
                    for i in range(193):
                        for k in (-1,0,1,65535,65536):
                            words.add(BASE+sign+(i<<17)+k)
                samples=[]
                for w in sorted(words):
                    vals=[fn(w) for fn in calls]
                    y=oracle[f](w)
                    assert len(set(vals))==1 and vals[0] in (0,y)
                    if w in dev[name]:
                        assert y==dev[name][w][0]
                    samples.append((w,vals[0],y,w in dev[name]))
                tests.append(samples)
        finally:
            _ctypes.FreeLibrary(lib._handle)
    return tests,sha(tu),density

def allocated(obj):
    off,=struct.unpack_from("<I",obj,32)
    step,n=struct.unpack_from("<HH",obj,46)
    return sum(struct.unpack_from("<I",obj,off+k*step+20)[0] for k in range(n)
               if struct.unpack_from("<I",obj,off+k*step+8)[0]&2)

def main():
    bank,src,raw,cert=design()
    dev=t.history()
    tests,h,density=native(dev,src,raw)
    rows={"script":sha(Path(__file__).read_bytes()),"plan":sha((HERE/"PLAN.md").read_bytes()),
          "pins":PINS,"kit":t.ref.REF,"host":h,"oracle":sha(json.dumps(tests).encode()),
          "words":sum(map(len,tests)),"census":save("counts.le",density),
          "hits":sum(x for x, in struct.iter_unpack("<I",density)),
          "packed":sha(raw),"parent":sha(bank),"by_lane":cert["by_chart"],
          "upper_micro":cert["max_live_micro"],"targets":{}}
    print(rows["words"],rows["hits"],rows["by_lane"],flush=True)
    isa=t.tool.isa()
    trace=bytearray()
    for mode in MODES:
        ir=companion(mode,bank,raw)
        for arch in ARCH:
            elf,asm=t.tool.t.target_obj(isa,ir,arch)
            sim=getattr(isa,t.tool.t.ARCH[arch][3])
            counts=defaultdict(Counter)
            for f,name in enumerate(FN):
                pc,maps,sizes,_=isa.image(elf,name+"_p")
                assert sizes[".rodata"]==len(bank if mode=="original" else raw)
                for w,y,ref,isdev in tests[f]:
                    got,n=sim(pc,maps,w)
                    assert got==y,(mode,arch,name,hex(w),hex(y),hex(got))
                    tag="out" if not BASE<=w%S<BASE+3*M else "hit" if y else "reject"
                    counts[name+"/"+tag][n]+=1
                    if isdev:
                        trace.extend([n,int(bool(y))])
            key=mode+"/"+arch
            rec={"object":sha(elf),"ir":sha(ir.encode()),"alloc":allocated(elf),
                 "fees":{k:dict(v) for k,v in counts.items()},"asm":sha(asm.encode())}
            rows["targets"][key]=rec
            if mode=="offset":
                save(arch+".s",asm.encode())
            print(key,rec["alloc"],{k:list(v) for k,v in counts.items()},flush=True)
    rows["llvm"]=isa.llvm.llvm_version_info
    rows["trace_order"]=[MODES,ARCH,FN,"ascending unsigned r05-public-portfolio words","uint8:n,hit"]
    rows["trace"]=save("fees.bin",bytes(trace))
    kit=(t.ref.KIT/"template.c").read_bytes()
    assert sha(kit)==t.ref.REF["template.c"]
    unit=cgen("offset",src,raw)+kit[kit.index(b"/* ---- fallback:"):]
    rows["unit"]=sha(unit)
    rows["unit_bytes"]=len(unit)
    if "--source" in sys.argv:
        (HERE/"entry.c").write_bytes(unit)
    save("receipt.json",(json.dumps(rows,indent=1)+"\n").encode())

if __name__=="__main__":
    main()
