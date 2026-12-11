"""Independent exact-c checks at range-reduction transitions and stratum points."""

import argparse
import ctypes as ct
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from build import HERE, sha
from host import ROOT, HEADER, HEADER_SHA

EXACT=ROOT/".runtime/eik-r01/template.c"
EXACT_SHA="3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"


def transition_words(table):
    ranges=set()
    transitions=set()
    for negative in (False,True):
        for r in table:
            e=118+r["row"]
            a=(e<<23)|((1<<31) if negative else 0)
            end=a+(1<<23)
            ranges.update((a-1,a,a+1,end-2,end-1,end))
            for j in range(192):
                ranges.add(a+j*(1<<15)+((0xbd3a7*j+e*83)&32767))
            b=r["negative_bias" if negative else "positive_bias"]
            c=r["C"]*(1 if negative else -1)
            last=None
            for w in range(a,end,512):
                q=((b+(w>>9)*c)&0xffffffff)>>15
                if last is not None and last!=q:
                    transitions.update((w-1,w))
                last=q
    return ranges,transitions


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("entry",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--manifest",type=Path,default=HERE/"build.json")
    args=p.parse_args()
    assert sha(EXACT.read_bytes())==EXACT_SHA and sha(HEADER.read_bytes())==HEADER_SHA
    rec=json.loads(args.manifest.read_bytes())
    assert rec["entry_sha256"]==sha(args.entry.read_bytes())
    groups=transition_words(rec["invariants"])
    words=sorted(set.union(*groups))
    cc=os.environ.get("CC","gcc")
    flags=[cc,"-shared","-O2","-std=c11","-ffreestanding","-fno-builtin","-include",str(HEADER)]
    with tempfile.TemporaryDirectory(prefix="eik-r05-row-exact-",dir=ROOT/".runtime") as d:
        temp=Path(d)
        loaded=[]
        try:
            for name,source,opts in (("trial",args.entry,["-DEIK_SEL=0"]),("exact",EXACT,[])):
                lib=temp/(name+(".dll" if os.name=="nt" else ".so"))
                subprocess.run(flags+opts+[str(source),"-o",str(lib)],check=True)
                g=ct.CDLL(str(lib))
                g.eik_exp.argtypes=[ct.c_uint32]
                g.eik_exp.restype=ct.c_uint32
                loaded.append(g)
            a,b=loaded
            for w in words:
                x,y=a.eik_exp(w),b.eik_exp(w)
                assert x==y,(f"{w:08x}",f"{x:08x}",f"{y:08x}")
        finally:
            if os.name=="nt":
                import _ctypes
                for obj in loaded:
                    _ctypes.FreeLibrary(obj._handle)
    result={"scope":"C exact-c transitions and fixed numerical grid; no score, not global",
            "source_sha256":rec["entry_sha256"],"exact_sha256":EXACT_SHA,
            "endpoints_and_grid":len(groups[0]),"quotient_transition_side_words":len(groups[1]),
            "deduplicated_compared":len(words),"mismatches":0,
            "input_sha256":hashlib.sha256(struct.pack(f"<{len(words)}I",*words)).hexdigest()}
    txt=json.dumps(result,indent=2)+"\n"
    args.out.write_text(txt,encoding="ascii",newline="\n")
    print(txt,end="")


if __name__=="__main__":
    main()
