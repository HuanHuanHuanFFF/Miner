"""Whole central natural-word census of the three C producers (not an exhaustive exact-c test)."""
from pathlib import Path
import json
import os
import subprocess as sp
import struct
from tempfile import TemporaryDirectory
import ctypes as ct
import _ctypes
from run import HERE, RT, KIT, sha, dump, time

DRIVER=b"""
uint32_t sweep(uint32_t *out) {
    for (uint32_t j=0;j<18;j++) {
        uint32_t base=0x3d000000u+((j%9)<<23)+((j/9)<<31);
        for (uint32_t t=0;t<8388608u;t++) {
            uint32_t w=base+t;
            uint32_t a=direct(w), b=fixed(w), c=nearby(w);
            if (a!=b || !a || !c || (a>1u && c>1u && a!=c)) return w;
            out[4*j+((a>1u)?2u:0u)+((c>1u)?1u:0u)]++;
        }
    }
    return 0u;
}
"""


def main():
    start=time()
    header=RT/"eik.h"
    assert sha(header.read_bytes())==KIT["eik.h"]
    b=(HERE/"host.c").read_bytes()
    assert sha(b)==json.loads((HERE/"host.json").read_bytes())["files"]["host.c"]
    source=b.split(b"uint32_t closed(")[0]+DRIVER
    with TemporaryDirectory(dir=HERE) as tmp:
        tmp=Path(tmp)
        cc=os.getenv("CC","gcc")
        lib=tmp/("vol.dll" if os.name=="nt" else "vol.so")
        flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-shared",
               "-fsanitize=undefined","-fsanitize-undefined-trap-on-error"]
        if os.name!="nt":
            flags.append("-fPIC")
        sp.run([cc,*flags,"-include",str(header),"-x","c","-","-o",str(lib)],cwd=tmp,
               input=source,env={**os.environ,**dict.fromkeys(("TEMP","TMP","TMPDIR"),str(tmp))},
               check=True,timeout=12)
        a=(ct.c_uint32*72)()
        dll=ct.CDLL(str(lib))
        try:
            dll.sweep.argtypes,dll.sweep.restype=[ct.POINTER(ct.c_uint32)],ct.c_uint32
            error=dll.sweep(a)
            assert error==0,hex(error)
        finally:
            if os.name=="nt": _ctypes.FreeLibrary(dll._handle)
            else: _ctypes.dlclose(dll._handle)
    groups=list(struct.iter_unpack("<IIII",bytes(a)))
    assert all(sum(r)==1<<23 for r in groups)
    totals=list(map(sum,zip(*groups)))
    print(start,time(),totals)
    dump("volume.json",{"started":start,"end":time(),"flags":flags,
        "driver_sha256":sha(Path(__file__).read_bytes()),"whole_source_sha256":sha(source),
        "order":"positive e=-5..3; negative e=-5..3. neither, nearby only, direct/fixed only, both.",
        "totals":totals,"groups":groups,"words":sum(totals),
        "scope":"exact quotient vs correction always equal, all jointly certified returns agree; "
        "no oracle in sweep; certification proof separate."})


if __name__=="__main__":
    main()
