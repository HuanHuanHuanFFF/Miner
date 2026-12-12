"""Host-only exit tracing. The only target counts are from two developer members."""
import ctypes as ct
from datetime import datetime
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
M=HERE.parents[1]/"r05-resume/measurement"
SOURCE=M/"run-48755072668/eik-r03-90m-48755072668/former-50.c"
ZIP=M/"artifact-48755072668.zip"
HEADER=HERE.parents[4]/".runtime/eik-r01/eik.h"
T=("rv32im","thumbv6m")
F=("exp","sigmoid","tanh")
U=1<<23
N=256
REF="88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
ZS="23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"


def sha(x):
    return sha256(x).hexdigest()


def dump(n,x):
    (HERE/n).write_bytes((json.dumps(x,indent=2)+"\n").encode())


def history():
    assert sha(ZIP.read_bytes())==ZS
    with ZipFile(ZIP) as z:
        summary=json.loads(z.read("r05-public-portfolio.json"))
        payload=z.read("r05-public-portfolio.jsonl.gz")
    assert sha(payload)==summary["raw_sha256"] and summary["source_sha256"]["50"]==REF
    rows={(t,f):{} for t in T for f in F}
    for line in gzip.decompress(payload).splitlines():
        t,f,w,y,c=json.loads(line)
        rows[t,f][int(w,16)]=(int(y,16),c["50"])
    assert all(len(d)==6728 for d in rows.values())
    return rows,summary


def instrument():
    src=SOURCE.read_bytes()
    assert sha(src)==REF
    out=["static uint32_t cp_tag;"]
    ids={}
    for n,s in enumerate(src.decode().splitlines(),1):
        if 750<=n<=1884 or 3020<=n<=3387 or 3481<=n<=3860 or 4092<=n<=4802:
            if re.search(r"\breturn\s",s):
                assert s.strip().startswith("return ") and s.rstrip().endswith(";"),(n,s)
                ids[n]=s.strip()
                s=s.replace("return ",f"return (cp_tag=cp_tag?cp_tag:{n}u), ")
        out.append(s)
    out.append("""
uint32_t cp_run(uint32_t f,uint32_t w,uint32_t *tag) {
    cp_tag=0;
    uint32_t y=f==0 ? eik_exp(w) : f==1 ? eik_sigmoid(w) : eik_tanh(w);
    *tag=cp_tag;
    return y;
}
uint32_t cp_density(uint32_t f,uint32_t start,uint32_t step,uint32_t *hist) {
    uint32_t stamp=0;
    for (uint32_t i=0;i<256;++i) {
        uint32_t z=(start+i*step)^0x9e3779b9u;
        z=(z^(z>>16))*0x7feb352du;
        z=(z^(z>>15))*0x846ca68bu;
        z^=z>>16;
        uint32_t w=start+i*step+(z&(step-1)), id;
        stamp+=cp_run(f,w,&id);
        hist[id]++;
    }
    return stamp;
}""")
    return ("\n".join(out)+"\n").encode(),ids


def main():
    start=datetime.now().astimezone().isoformat()
    data,summary=history()
    src,lines=instrument()
    assert sha(HEADER.read_bytes())=="a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    out=[]
    flags=["-std=c11","-O2","-shared","-ffreestanding","-fno-builtin","-fwrapv","-fno-strict-aliasing"]
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        env=dict(os.environ,TEMP=td,TMP=td,TMPDIR=td)
        ver=subprocess.check_output(["gcc","-dumpfullversion"],cwd=td,env=env,timeout=5).decode().strip()
        for t in T:
            dll=Path(td)/(t+".dll")
            selector=int(t==T[0])
            subprocess.run(["gcc",*flags,f"-DEIK_SEL={selector}","-include",str(HEADER),"-x","c","-","-o",str(dll)],
                           input=src,check=True,env=env,cwd=td,timeout=22)
            lib=ct.CDLL(str(dll))
            try:
                u=ct.c_uint32
                lib.cp_run.argtypes=[u,u,ct.POINTER(u)]
                lib.cp_run.restype=u
                lib.cp_density.argtypes=[u,u,u,ct.POINTER(u)]
                lib.cp_density.restype=u
                ids=[k for k in lines if (k<2000)==bool(selector)]
                for f in F:
                    seen=set()
                    for w,(y,c) in sorted(data[t,f].items()):
                        slot=u(0)
                        actual=lib.cp_run(F.index(f),w,ct.byref(slot))
                        assert actual==y and slot.value in ids,(t,f,hex(w),hex(y),hex(actual),slot.value)
                        span=U//(64 if 96<=((w>>23)&255)<=134 else 4)
                        a=w&-span
                        assert a not in seen
                        seen.add(a)
                        hist=(u*5000)()
                        stamp=lib.cp_density(F.index(f),a,span//N,hist)
                        counts=[[j,hist[j]] for j in ids if hist[j]]
                        assert sum(k for j,k in counts)==N
                        out.append([t,f,w,c,slot.value,counts,stamp])
            finally:
                if os.name=="nt":
                    from _ctypes import FreeLibrary
                    FreeLibrary(lib._handle)
    blob=gzip.compress("".join(json.dumps(r,separators=(",",":"))+"\n" for r in out).encode(),mtime=0)
    (HERE/"exits.jsonl.gz").write_bytes(blob)
    info={"source_sha256":REF,"zip_sha256":ZS,"payload_sha256":summary["raw_sha256"],"gcc":ver,
          "flags":flags,"host_sha256":sha(src),"trace_sha256":sha(blob),"n_dev":len(out),
          "n_natural":N*len(out),"start":start,"end":datetime.now().astimezone().isoformat(),
          "fields":["target","function","dev_word","old_cost","exit","natural_exit_hist","natural_output_checksum_mod32"],
          "returns":sorted(lines)}
    dump("labels.json",info)
    print(info["n_dev"],info["n_natural"],info["end"])


if __name__=="__main__":
    main()
