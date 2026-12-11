"""Verify the unmodified row record before transferring the exp rewrite."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from build import BASE, PIN, sha
from host import ROOT, HEADER, HEADER_SHA

DRIVER=r"""
#include <stddef.h>
int main(void)
{
    if (sizeof(struct t_ep) != 16 || offsetof(struct t_ep,t_aux) != 12 ||
        sizeof(t_xrow)/sizeof(t_xrow[0]) != 12 ||
        sizeof(t_eps)/sizeof(t_eps[0]) < 512) return 2;
    for (uint32_t s=0; s<12u; ++s) {
        struct t_xr r=t_xrow[s];
        if (r.t_rb!=(const uint8_t *)&t_eps[0].t_aux ||
            r.t_rK!=1317922824u || r.t_rM!=0u-(512u<<s) ||
            (r.t_rB&31u)!=9u || (r.t_rB2&31u)!=9u) return 3;
    }
    return 0;
}
"""


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--base",type=Path)
    p.add_argument("--base-sha256")
    args=p.parse_args()
    assert (args.base is None)==(args.base_sha256 is None)
    base,digest=(BASE,PIN) if args.base is None else (args.base,args.base_sha256)
    assert sha(base.read_bytes())==digest and sha(HEADER.read_bytes())==HEADER_SHA
    cc=os.environ.get("CC","gcc")
    with tempfile.TemporaryDirectory(prefix="eik-r05-row-base-",dir=ROOT/".runtime") as td:
        w=Path(td)
        src=w/"host-layout.c"
        src.write_bytes(base.read_bytes()+DRIVER.encode("ascii"))
        exe=w/("check.exe" if os.name=="nt" else "check")
        subprocess.run([cc,"-O2","-std=c11","-DEIK_SEL=0","-include",str(HEADER),
                        str(src),"-o",str(exe)],check=True)
        subprocess.run([str(exe)],check=True)
    result={"scope":"C host audit of all 12 exp reduction records; not target code size or whole-source proof",
            "source_sha256":digest,"header_sha256":HEADER_SHA,
            "driver_sha256":sha(DRIVER.encode("ascii")),"records":12,"agree":True}
    data=json.dumps(result,indent=2)+"\n"
    args.out.write_text(data,encoding="ascii",newline="\n")
    print(data,end="")


if __name__=="__main__":
    main()
