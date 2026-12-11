"""Read exact-c at the two ends of all low-digit strips, sharing neighbouring ends."""
import _ctypes
import ctypes as ct
from datetime import datetime
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import struct
import subprocess as sp
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
KIT = ROOT/".runtime/eik-r01"
PINS = {"template.c":"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
        "eik.h":"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"}
PLAN = "69c271447956cdd7307f7ad4baE46730f8a5cebb1b30cf87398ae9ddeeaab87f".lower()
FN = ("exp","sigmoid","tanh")
S,N,M,L,D = 1<<31,1<<23,65536,128,512
assert M*L==N and M==D*L
FLOW = HERE/"natural.delta16.gz"


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha(b):
    return sha256(b).hexdigest()


def dump(path,obj):
    (HERE/path).write_bytes((json.dumps(obj,indent=2,ensure_ascii=False)+"\n").encode())


def lanes():
    for f in FN:
        for s in (0,S):
            for e in range(-5,4):
                yield f, s+N*(e+127)


def decode():
    raw = gzip.decompress(FLOW.read_bytes())
    size = 4+2*(L*(L+1)-1)
    assert len(raw)==54*size
    for i,(f,w) in enumerate(lanes()):
        offset = i*size
        ys = [struct.unpack_from("<I",raw,offset)[0]]
        for d, in struct.iter_unpack("<h",raw[offset+4:offset+size]):
            ys.append(ys[-1]+d)
        yield f,w,ys


def engine(tmp):
    cc = os.getenv("CC","gcc")
    assert all(sha((KIT/p).read_bytes())==v for p,v in PINS.items())
    dll = tmp/("rank.dll" if os.name=="nt" else "rank.so")
    flags = ["-std=c11","-O2","-ffreestanding","-fno-builtin","-shared","-fsanitize=undefined",
             "-fsanitize-undefined-trap-on-error"]
    if os.name!="nt":
        flags.append("-fPIC")
    env = {**os.environ, **dict.fromkeys(("TMP","TEMP","TMPDIR"),str(tmp))}
    sp.run([cc,*flags,"-include",str(KIT/"eik.h"),str(KIT/"template.c"),"-o",str(dll)],
           check=True,cwd=tmp,env=env,timeout=25)
    lib = ct.CDLL(str(dll))
    b, raw = bytearray(),bytearray()
    try:
        for f,w in lanes():
            fn = getattr(lib,"eik_"+f)
            fn.argtypes,fn.restype = [ct.c_uint32],ct.c_uint32
            ys = [fn(w+t*M+min(j*D,M-1)) for t in range(L) for j in range(L+1)]
            raw.extend(struct.pack(f"<{len(ys)}I",*ys))
            b.extend(struct.pack("<I",ys[0]))
            b.extend(struct.pack(f"<{len(ys)-1}h",*(y-x for x,y in zip(ys,ys[1:]))))
    finally:
        if os.name=="nt":
            _ctypes.FreeLibrary(lib._handle)
        else:
            _ctypes.dlclose(lib._handle)
    return b,raw,{"compiler":sp.check_output([cc,"--version"],env=env,cwd=tmp,text=True,
                                              timeout=10).splitlines()[0],"flags":flags}


def main():
    start=stamp()
    assert sha((HERE/"PLAN.md").read_bytes())==PLAN
    with TemporaryDirectory(dir=HERE) as tmp:
        data,raw,cc = engine(Path(tmp))
    FLOW.write_bytes(gzip.compress(data,mtime=0))
    assert b"".join(struct.pack(f"<{len(y)}I",*y) for _,_,y in decode())==raw
    dump("natural.json",{"started":start,"finished":stamp(),"plan_sha256":PLAN,
         "source_sha256":sha(Path(__file__).read_bytes()),"kit_files":PINS,
         "python":platform.python_version(),**cc,"calls":len(raw)//4,
         "grid":"for f,base in lanes(); for t in 0..127; for j in 0..128; "
                "base+65536*t+min(512*j,65535)", "raw_u32le_sha256":sha(raw),
         "flow_sha256":sha(FLOW.read_bytes())})
    print(start,stamp(),len(raw)//4,sha(raw))


if __name__=="__main__":
    main()
