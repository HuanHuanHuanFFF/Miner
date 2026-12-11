"""Bind generated C bytes to full interval and exact-c transition checks."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from generate import HERE, HI, LO, make_rows, source

ROOT=HERE.parents[4]
HEADER=ROOT/".runtime/eik-r01/eik.h"
PARENT=HERE.parents[1]/"r03-90m/analysis/public-champion-50.c"
EXACT=ROOT/".runtime/eik-r01/template.c"
HASHES={
    HEADER:"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca",
    PARENT:"88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3",
    EXACT:"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("candidate",type=Path)
    ap.add_argument("out",type=Path)
    args=ap.parse_args()
    assert all(sha(p)==h for p,h in HASHES.items())
    assert source(*(a:=make_rows())[:2])==args.candidate.read_bytes()
    words={v for x in a[2] for v in (x["below"],x["at"])}
    for s in (0,1<<31):
        for w in range(LO,HI,0x7ffb):
            words.add(w|s)
        words.add((HI-1)|s)
    samples="".join(f"{w:08x}\n" for w in sorted(words))
    gcc=os.environ.get("CC","gcc")
    flags=[gcc,"-O2","-std=c11","-ffreestanding","-fno-builtin","-include",str(HEADER)]
    result={"source_sha256":sha(args.candidate),"parent_sha256":HASHES[PARENT],
            "exact_sha256":HASHES[EXACT],"audit_input_sha256":hashlib.sha256(samples.encode("ascii")).hexdigest(),
            "selectors":{}}
    with tempfile.TemporaryDirectory(prefix="eik-r05-carry-",dir=ROOT/".runtime") as d:
        t=Path(d)
        def rename(src,n,opts=[]):
            link=t/f"{n}.o"
            subprocess.run(flags+opts+[f"-Deik_exp={n}_exp",f"-Deik_tanh={n}_tanh",
                f"-Deik_sigmoid={n}_sigmoid","-c",str(src),"-o",str(link)],check=True)
            return link
        exact=rename(EXACT,"exact")
        for selector in (0,1):
            parent=rename(PARENT,"parent",[f"-DEIK_SEL={selector}"])
            images=t/("check.exe" if os.name=="nt" else "check")
            subprocess.run(flags+["-fsanitize=undefined","-fsanitize-undefined-trap-on-error",
                str(args.candidate),str(HERE/"check.c"),str(exact),str(parent),"-o",str(images)],check=True)
            result["selectors"][str(selector)]=json.loads(subprocess.check_output(
                [str(images)],input=samples,text=True))
    payload=json.dumps(result,indent=2)+"\n"
    args.out.write_text(payload,encoding="ascii",newline="\n")
    print(payload,end="")


if __name__=="__main__":
    main()
