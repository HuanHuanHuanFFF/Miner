"""Seed-independent GCC UB-trap comparison for both original selectors."""
import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

from build import HERE, PARENT, PIN, sha

HEADER=HERE.parents[4]/".runtime/eik-r01/eik.h"
HEADER_SHA="a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
FNS=("sigmoid","tanh","exp")
FLAGS=["-std=c11","-O2","-ffreestanding","-fno-builtin",
       "-ftrivial-auto-var-init=zero","-fsanitize=undefined",
       "-fsanitize-undefined-trap-on-error","-ftrapv"]


def run(sel):
    assert sha(PARENT.read_bytes())==PIN and sha(HEADER.read_bytes())==HEADER_SHA
    refs={"base":PARENT,"prune":HERE/"prune.c","cfg":HERE/"entry.c"}
    hashes={n:sha(p.read_bytes()) for n,p in refs.items()}
    assert hashes["prune"]==json.loads((HERE/"prune-build.json").read_text())["entry_sha256"]
    assert hashes["cfg"]==json.loads((HERE/"build.json").read_text())["entry_sha256"]
    cc=os.environ.get("CC","gcc")
    gcc=subprocess.check_output([cc,"--version"],text=True).splitlines()[0]
    cc_driver=HERE/"check.c"
    with tempfile.TemporaryDirectory(dir=HERE,prefix=f"work-{sel}-") as work:
        t=Path(work)
        env=os.environ|{x:work for x in ("TEMP","TMP","TMPDIR")}

        def invoke(aa,*,capture=False,seconds=45):
            return subprocess.run([str(x) for x in aa],cwd=HERE,env=env,check=True,
                                  stdout=subprocess.PIPE if capture else None,timeout=seconds).stdout
        obj=[]
        for label,path in refs.items():
            p=t/(label+".o")
            rn=[f"-Deik_{fn}={label}_{fn}" for fn in FNS]
            invoke([cc,*FLAGS,*rn,f"-DEIK_SEL={sel}","-include",HEADER,"-c",path,"-o",p])
            obj.append(p)
        exe=t/"check.exe"
        invoke([cc,*FLAGS,cc_driver,*obj,"-o",exe])
        start=perf_counter()
        counter=json.loads(invoke([exe],capture=True,seconds=180))
        elapsed=round(perf_counter()-start,3)
    assert counter["total"]>100_000_000
    rec={"selector":sel,"gcc":gcc,"flags":FLAGS,"sources_sha256":hashes,
         "header_sha256":HEADER_SHA,"driver_sha256":sha(cc_driver.read_bytes()),
         "comparisons_vs_parent":counter,"mismatches":0,"native_exe_seconds":elapsed,
         "scope":"seedless signed-exponent grid and dense natural/threshold/NaN intervals; not official fullcheck"}
    txt=json.dumps(rec,indent=2)+"\n"
    (HERE/f"check-selector-{sel}.json").write_bytes(txt.encode("ascii"))
    print(txt,end="")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("selector", nargs="?",type=int,choices=(0,1))
    sel=ap.parse_args().selector
    for e in ((0,1) if sel is None else (sel,)):
        run(e)
