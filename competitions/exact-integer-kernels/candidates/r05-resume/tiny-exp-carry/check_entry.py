"""Host differential for the actual integrated entry, independent of score seeds."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from host import HEADER, HERE, ROOT, PARENT, HASHES, sha


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("entry",type=Path)
    ap.add_argument("out",type=Path)
    args=ap.parse_args()
    entry_hash=sha(args.entry)
    assert entry_hash==json.loads((HERE/"entry-build.json").read_bytes())["entry_sha256"]
    assert sha(PARENT)==HASHES[PARENT] and sha(HEADER)==HASHES[HEADER]
    cc=os.environ.get("CC","gcc")
    flags=[cc,"-O2","-std=c11","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero"]
    audit=["-fsanitize=undefined","-fsanitize-undefined-trap-on-error"]
    report={"entry_sha256":entry_hash,"parent_sha256":HASHES[PARENT],
            "header_sha256":HASHES[HEADER],"selectors":{}}
    with tempfile.TemporaryDirectory(prefix="eik-r05-tiny-closure-",dir=ROOT/".runtime") as d:
        t=Path(d)
        for selector in (0,1):
            objects=[]
            for name,src,extra in (("parent",PARENT,[]),("test",args.entry,audit)):
                obj=t/(name+".o")
                names=[f"-Deik_{fn}={name}_{fn}" for fn in ("exp","tanh","sigmoid")]
                subprocess.run(flags+extra+names+[f"-DEIK_SEL={selector}",
                    "-include",str(HEADER),"-c",str(src),"-o",str(obj)],check=True)
                objects.append(str(obj))
            exe=t/("check.exe" if os.name=="nt" else "check")
            subprocess.run(flags+["-include",str(HEADER),str(HERE/"check_entry.c")]
                           +objects+["-o",str(exe)],check=True)
            report["selectors"][str(selector)] = json.loads(subprocess.check_output([str(exe)]))
    payload=json.dumps(report,indent=2)+"\n"
    args.out.write_text(payload,encoding="ascii",newline="\n")
    print(payload,end="")


if __name__=="__main__":
    main()
