"""Full independent integer sweep plus exact-c cold and boundary comparison."""
import _ctypes
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from design import HERE, ROOT, SIGN, START, M, HALF, N, OFF, CUT, stamp, sha, dump

KIT=ROOT/".runtime/eik-r01"
PINS={"template.c":"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
      "eik.h":"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"}

def history():
    p=HERE.parent/"bitstream-engine"
    pins={"budget.py":"d8a1207bff986a337458e1c8b4e875bd3da15aa3a7620fffbc607d9e125e3fd6",
          "screen.py":"ff87b2de7a5bdb5b77b6e05574c145dbb32a260d8703eb6119ff78c79875cb81"}
    assert all(sha((p/n).read_bytes())==v for n,v in pins.items())
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(p))
    import budget as dev
    sys.path.pop(0)
    d,trace=dev.history()
    return d,dev,{"loader":pins,"source":dev.REF,"archive":dev.ZIP_SHA,"trace":trace}


DRIVER=b"""
uint32_t sweep(uint32_t w0,uint32_t *values,uint32_t *ncold) {
    uint32_t n=0;
    for(uint32_t i=0;i<8388608u;i++) {
        uint32_t w=w0+i;
        uint32_t z=(w>>31)?(0xbfffffffu-w+12824u+(513u<<14)):(w-0x3f800000u+3560u);
        uint32_t y=paired(w);
        uint32_t hot=cell_eval(w,z,1u);
        if (!(w>>31) && y!=positive(w)) return w;
        if (y<2u || (hot>1u && y!=hot)) return w;
        if (hot==1u) {
            if (y!=eik_exp(w)) return w;
            ++n;
        }
        values[i]=y;
    }
    ncold[0]=n;
    return 0u;
}
uint32_t cold_state(uint32_t w) {
    if (((w<<1)>>24)!=127u) return 0u;
    uint32_t z=(w>>31)?(0xbfffffffu-w+12824u+(513u<<14)):(w-0x3f800000u+3560u);
    return cell_eval(w,z,1u);
}
uint32_t closed(uint32_t w) {
    uint32_t y=paired(w);
    return y ? y : eik_exp(w);
}
"""


def reference_sweep(vals,sign):
    # Independent Q144 start exp(1) and exp(1/M). Positive term recurrence.
    Q=1<<144
    def compute(d):
        v=a=Q
        for j in range(1,51):
            v=v//(d*j)
            a+=v
        # Lower losses <100 ticks; tail < 2/51! < one tick.
        b=a+101
        if sign: return Q*Q//b,-(-Q*Q//a)
        return a,b
    a,b=compute(1)
    u,v=compute(M)
    seen=set()
    for i,y in enumerate(vals):
        # Compare with true rank cell using ideal binade. At possible seam
        # the classifier uses VALUE, not the returned exponent.
        e=a.bit_length()-145
        assert e==b.bit_length()-145
        if i==0 or e not in seen:
            seen.add(e)
            if i: assert i==CUT
        sh=144+e-23
        half=1<<(sh-1)
        m=(a+half)>>sh
        assert m==(b+half)>>sh and y==(126+e)*M+m,(i,hex(y),e,m)
        a,b=a*u>>144,-((-b*v)>>144)
    assert len(seen)==2
    return b-a


def samples(dev):
    words=set(dev)
    for sign in (0,1):
        base=START+sign*SIGN
        for boundary in (0,M,CUT):
            words.update(base+boundary+i for i in range(-16,17))
        for row in range(513):
            for offset in (0,HALF,N-1):
                z=row*N-OFF[sign]+offset
                if 0<=z<M:
                    words.add(base+(M-1-z if sign else z))
    keys=gzip.decompress((HERE/"obligations.jsonl.gz").read_bytes())
    words.update(json.loads(line)[2] for line in keys.splitlines())
    return sorted(words)


def compile_and_run(tmp,data,words,stats):
    assert all(sha((KIT/f).read_bytes())==v for f,v in PINS.items())
    cc=os.getenv("CC","gcc")
    opt=["-std=c11","-O2","-ffreestanding","-fno-builtin","-shared",
         "-fsanitize=undefined","-fsanitize-undefined-trap-on-error"]
    if os.name!="nt": opt.append("-fPIC")
    env={**os.environ,**dict.fromkeys(("TMP","TEMP","TMPDIR"),str(tmp))}
    path=tmp/("host.dll" if os.name=="nt" else "host.so")
    sp.run([cc,*opt,"-include",str(KIT/"eik.h"),str(KIT/"template.c"),"-x","c","-","-o",str(path)],
           cwd=tmp,env=env,input=data,check=True,timeout=15)
    lib=ct.CDLL(str(path))
    receipt=[]
    rows=[]
    try:
        def u32(n):
            fn=getattr(lib,n)
            fn.restype,fn.argtypes=ct.c_uint32,[ct.c_uint32]
            return fn
        ref,positive,paired,heat,cold,closed=map(u32,("eik_exp","positive","paired","heat","cold_state","closed"))
        for w in words:
            y=ref(w)
            a,b,h,d=positive(w),paired(w),heat(w),cold(w)
            assert (a==0 or a==y) and (b==0 or b==y)
            assert h==0 or h==1 or h==a
            assert d==0 or d==1 or d==b
            assert closed(w)==y
            rows.append([w,y,a,b,h,d])
        vals=(ct.c_uint32*M)()
        ncold=ct.c_uint32()
        lib.sweep.restype=ct.c_uint32
        lib.sweep.argtypes=[ct.c_uint32,ct.POINTER(ct.c_uint32),ct.POINTER(ct.c_uint32)]
        for sign in (0,1):
            st=stamp()
            bad=lib.sweep(START+sign*SIGN,vals,ct.byref(ncold))
            assert not bad,hex(bad)
            assert ncold.value==stats[sign]["cold"]
            mid=stamp()
            width=reference_sweep(vals,sign)
            receipt.append({"sign":sign,"start":st,"exact_c_done":mid,"finish":stamp(),
                 "words":M,"exact_c_on_cold":ncold.value,"exp_q144_width_final":width,
                 "c_output_u32le_sha256":sha(bytes(vals))})
            print(receipt[-1])
    finally:
        if os.name=="nt": _ctypes.FreeLibrary(lib._handle)
        else: _ctypes.dlclose(lib._handle)
    return receipt,rows,{"flags":opt,"cc":sp.check_output([cc,"--version"],env=env,cwd=tmp,
                                              text=True,timeout=10).splitlines()[0]}


def main():
    start=stamp()
    d=json.loads((HERE/"design.json").read_bytes())
    buf=(HERE/"cells.bin").read_bytes()
    assert sha(buf)==d["table_sha256"] and not d["misses"] and OFF==[3560,12824]
    assert d["driver_sha256"]==sha((HERE/"design.py").read_bytes())
    table="static const struct cell rows[1026]={\n"+",\n".join(
             "{%du,%du}"%(h,c) for h,c in struct.iter_unpack("<II",buf))+"};\n"
    src=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",table.encode())+DRIVER
    (HERE/"generated.c").write_bytes(src)
    grid,dev,pins=history()
    words=samples(grid["rv32im","exp"])
    with TemporaryDirectory(dir=HERE) as tmp:
        receipt,rows,cc=compile_and_run(Path(tmp),src,words,d["stats"])
    flow=gzip.compress(b"".join(struct.pack("<6I",*r) for r in rows),mtime=0)
    (HERE/"host.u32le.gz").write_bytes(flow)
    dump("host.json",{"start":start,"finish":stamp(),"pins":PINS,"history":pins,**cc,
          "files":{n:sha((HERE/n).read_bytes()) for n in
                 ("host.py","design.json","cells.bin","core.c","generated.c","host.u32le.gz")},
          "columns":"raw,exact,positive,paired,heat_positive,heat_paired",
          "sweeps":receipt,"target_words":len(rows),"target_exact_fallback":sum(not r[3] for r in rows)})
    print(stamp(),len(rows))


if __name__=="__main__":
    main()
