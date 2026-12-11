"""Exact arithmetic-equivalence census over the modified Thumb exp range."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from build import BASE, HERE, PIN, make, sha

ROOT=HERE.parents[4]
PARENT=HERE.parents[1]/"r03-90m/analysis/public-champion-50.c"
PARENT_SHA="88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
HEADER=ROOT/".runtime/eik-r01/eik.h"
HEADER_SHA="a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("entry",type=Path)
    ap.add_argument("out",type=Path)
    ap.add_argument("--base",type=Path)
    ap.add_argument("--base-sha256")
    ap.add_argument("--typed-tail",action="store_true")
    args=ap.parse_args()
    assert sha(HEADER.read_bytes())==HEADER_SHA and sha(PARENT.read_bytes())==PARENT_SHA
    assert (args.base is None)==(args.base_sha256 is None)
    base,expected=(BASE,PIN) if args.base is None else (args.base,args.base_sha256)
    assert make(base.read_bytes(),expected,args.typed_tail)[0]==args.entry.read_bytes()
    cc=os.environ.get("CC","gcc")
    flags=[cc,"-O2","-std=c11","-ffreestanding","-fno-builtin",
           "-ftrivial-auto-var-init=zero","-include",str(HEADER),"-DEIK_SEL=0"]
    if args.typed_tail:
        flags.append("-DAUDIT_TAIL=1")
    first,last=0x3a800000,0x43000000 if args.typed_tail else 0x41000000
    record={"entry_sha256":sha(args.entry.read_bytes()),"reference_sha256":PARENT_SHA,
            "base_of_generator_sha256":expected,"header_sha256":HEADER_SHA,
            "scope":"live thresholds and all x with unbiased exponent -10.."
                    +("6" if args.typed_tail else "2")
                    +"; unscored; selector 1 unchanged by generator"}
    with tempfile.TemporaryDirectory(dir=ROOT/".runtime",prefix="eik-r05-row-invariants-") as td:
        work=Path(td)
        objs=[]
        for label,src in (("before",PARENT),("after",args.entry)):
            o=work/(label+".o")
            subprocess.run(flags+[f"-Deik_{fn}={label}_{fn}" for fn in ("exp","sigmoid","tanh")]
                +["-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-c",str(src),"-o",str(o)],check=True)
            objs.append(str(o))
        exe=work/("test.exe" if os.name=="nt" else "test")
        subprocess.run(flags+objs+[str(HERE/"check.c"),"-o",str(exe)],check=True)
        p=subprocess.run([str(exe)],capture_output=True)
        if p.returncode==0:
            record["calls"]=json.loads(p.stdout)
        else:
            record.update(exit=p.returncode,stderr=p.stderr.decode(errors="replace"),diagnostic=[])
            # Isolate instead of attributing a shared inherited trap to the
            # arithmetic rewrite. Never record a trap as a passing census.
            for label in ("before","after"):
                for sign in (0,1<<31):
                    lo,hi=first|sign,last|sign
                    def rc(a,b):
                        return subprocess.run([str(exe),label,f"{a:x}",f"{b:x}"],
                                              capture_output=True).returncode
                    r=rc(lo,hi)
                    if r==0:
                        record["diagnostic"].append(dict(source=label,sign=sign,exit=0))
                        continue
                    while hi-lo>1:
                        m=(lo+hi)//2
                        if rc(lo,m)!=0:
                            hi=m
                        else:
                            lo=m
                    assert rc(lo,hi)==r
                    record["diagnostic"].append(dict(source=label,sign=sign,
                                                      exit=r,first_word=f"{lo:08x}"))
    payload=json.dumps(record,indent=2)+"\n"
    args.out.write_text(payload,encoding="ascii",newline="\n")
    print(payload,end="")
    return p.returncode!=0


if __name__=="__main__":
    raise SystemExit(main())
