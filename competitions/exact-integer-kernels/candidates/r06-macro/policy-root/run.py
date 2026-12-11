"""Check every changing small-leaf cell and replay each ABI on public development words."""
from collections import Counter,defaultdict
import ctypes as ct,_ctypes
from contextlib import contextmanager
import os,struct,subprocess,tempfile
import tree as q

def save(name,data):
    p=q.HERE/name
    if "--emit" in q.sys.argv:
        p.write_bytes(data)
    else:
        assert data==p.read_bytes(),p
    return q.sha(data)

def partitions(f):
    """For fixed sign and exponent return all intervals on which the C math is constant."""
    a,b,_=q.bands(f)
    for e in range(a>>24,b>>24):
        for neg in range(2):
            k=(127 if f=="exp" else 128)-e-neg
            step=1<<k
            assert 12<=k<=25
            lo,hi=(-2*q.M+1,-q.M) if neg else (q.M,2*q.M-1)
            total=0
            for j in range(lo//step,hi//step+1):
                l=max(lo,j*step)
                h=min(hi,(j+1)*step-1)
                if f=="exp":
                    assert abs(2*j+1)<=513 and 0<26+neg-k<32
                    shift=(2*j+1)**2>>(26+neg-k)
                else:
                    shift=neg-1
                # RNE output delta = floor((b+shift+step/2)/step)
                half=(step>>1)+shift
                z=l
                while z<=h:
                    m=(z+half)//step
                    last=min(h,(m+1)*step-1-half)
                    base=(neg<<31)+(e<<23)-q.M
                    expected=(0x3f800000 if f=="exp" else 0x3f000000)+m
                    yield (base+abs(z),base+abs(last),expected)
                    total+=last-z+1
                    z=last+1
            assert total==q.M

@contextmanager
def host():
    for name,h in q.ref.REF.items():
        assert q.sha((q.ref.KIT/name).read_bytes())==h
    with tempfile.TemporaryDirectory(dir=q.HERE) as d:
        p=q.Path(d)
        (p/"probes.c").write_bytes(q.compiled_c())
        out=p/"host.dll"
        cmd=["gcc","-O2","-std=c11","-ffreestanding","-fno-builtin","-fPIC",
            "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-shared",
            "-include",str(q.ref.KIT/"eik.h"),str(q.ref.KIT/"template.c"),
            "probes.c","-o",str(out)]
        subprocess.run(cmd,cwd=p,check=True,timeout=25,
                       env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),d))
        lib=ct.CDLL(str(out))
        def bind(name):
            fn=getattr(lib,name)
            fn.argtypes=[ct.c_uint32]
            fn.restype=ct.c_uint32
            return fn
        try:
            yield bind
        finally:
            _ctypes.FreeLibrary(lib._handle)

def native(bind,dev):
    data={}
    tests={}
    for f in q.FN:
        ref=bind("eik_"+f)
        witness=bytearray()
        direct=bind("probe_"+f+"_work")
        cells=words=0
        for a,b,y in partitions(f):
            cells+=1
            words+=abs(b-a)+1
            for w in (a,b):
                actual=direct(w)
                assert y==actual==ref(w),(f,hex(w),hex(y),hex(actual))
                q.audit.verify(f,w,y)
            witness.extend(struct.pack("<III",a,b,y))
        checks=set(dev[f])
        for e in range(256):
            for sign in (0,q.S):
                checks.add((e<<23)+sign)
                checks.add((e<<23)+sign+q.M-1)
        checks.update([0x7f800001,0xff800001,0x7fc43210,0xffc43210])
        tests[f]=[(w,ref(w)) for w in sorted(checks)]
        for w,y in tests[f]:
            if w in dev[f]:
                assert dev[f][w][0]==y
        counts={}
        for v in q.VAR:
            probe=bind(f"probe_{f}_{v}")
            closed=bind(f"close_{f}_{v}")
            paths=Counter()
            for w,y in tests[f]:
                tag,z=q.classify(w,f,v)
                expected=z if tag=="work" else z|q.S if tag=="shoulder" else y
                assert probe(w)==expected and closed(w)==y,(f,v,hex(w),tag)
                paths[tag]+=1
            counts[v]=dict(paths)
        data[f]={"cell_count":cells,"cell_sha256":q.sha(witness),"proved_words":words,
                 "samples":len(checks),"real_closure_by_path":counts}
    return tests,data

def alloc(obj):
    off,=struct.unpack_from("<I",obj,32)
    size,n=struct.unpack_from("<HH",obj,46)
    sections=[struct.unpack_from("<10I",obj,off+i*size) for i in range(n)]
    return sum(v[5] for v in sections if v[2]&2)

def main():
    dev=q.history()
    with host() as bind:
        tests,report=native(bind,dev)
    print("Cell checks",[(f,x["cell_count"],x["proved_words"]) for f,x in report.items()],flush=True)
    dec=q.tool.isa()
    records={}
    trace=bytearray()
    for f in q.FN:
        for v in q.VAR:
            _,ir,name=q.emit(f,v)
            paths=[(w,*q.classify(w,f,v),y) for w,y in tests[f]]
            for arch in q.ARCH:
                elf,asm=q.tool.t.target_obj(dec,ir,arch)
                pc,maps,sizes,_=dec.image(elf,name)
                sim=getattr(dec,q.tool.t.ARCH[arch][3])
                fees=defaultdict(Counter)
                raw=bytearray()
                for w,tag,z,y in paths:
                    val,num=sim(pc,maps,w)
                    assert val==(z if tag=="work" else z|q.S if tag=="shoulder" else y)
                    fees[tag][num]+=1
                    raw.extend(struct.pack("<IIIB",w,y,val,num))
                    if w in dev[f]:
                        trace.append(num)
                rec={"elf":q.sha(elf),"asm":q.sha(asm.encode()),"ir":q.sha(ir.encode()),
                     "alloc":alloc(elf),"sections":sizes,"replay":q.sha(raw),
                     "fees":{k:dict(sorted(d.items())) for k,d in fees.items()}}
                records[f+"/"+v+"/"+arch]=rec
                print(f,v,arch,rec["alloc"],{k:list(d) for k,d in rec["fees"].items()},flush=True)
    cfg={"script":q.sha(q.Path(__file__).read_bytes()),"tree":q.sha((q.HERE/"tree.py").read_bytes()),
         "plan":q.sha((q.HERE/"PLAN.md").read_bytes()),"C":q.sha(q.compiled_c()),
         "pins":q.PINS,"kit":q.ref.REF,"llvm":dec.llvm.llvm_version_info,"native":report,
         "order":[q.FN,q.VAR,q.ARCH,"sorted unsigned development word"],
         "trace":save("fees.u8",bytes(trace)),"targets":records}
    save("result.json",(q.json.dumps(cfg,indent=1)+"\n").encode())

if __name__=="__main__":
    main()
