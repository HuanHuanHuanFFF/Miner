"""Recompute the frozen ranks using the pinned exact-c, not an emitted candidate."""
import ctypes as ct
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
import subprocess as sp
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
KIT=ROOT/".runtime/eik-r01"
REF={"template.c":"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
     "eik.h":"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"}


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def run():
    for n,d in REF.items():
        assert sha(KIT/n)==d
    s=json.loads((HERE/"screen.json").read_bytes())
    assert sha(HERE/"LAYOUT.md")==s["layout_sha256"]
    cc=os.environ.get("CC","gcc")
    args=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
          "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-include","eik.h"]
    complete=sha256()
    count=0
    with TemporaryDirectory(dir=ROOT/".runtime",prefix="second-scale-ref-") as d:
        work=Path(d)
        dll=work/("exact.dll" if os.name=="nt" else "exact.so")
        sp.run([cc,*args,"-I",str(KIT),"-shared",*(["-static-libgcc"] if os.name=="nt" else ["-fPIC"]),
                str(KIT/"template.c"),"-o",str(dll)],check=True,cwd=d,timeout=45,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),d))
        lib=ct.CDLL(str(dll))
        try:
            fns={}
            for f in ("exp","tanh","sigmoid"):
                g=getattr(lib,"eik_"+f)
                g.argtypes=[ct.c_uint32]
                g.restype=ct.c_uint32
                fns[f]=g
            for (fn,e),row in zip(s["lane_order"],s["raw_word_rows"],strict=True):
                assert len(row)==s["mantissa_grid_last"]+1
                neg=1<<31 if fn.endswith("-") else 0
                f=fns[fn.rstrip("+-")]
                for j,want in enumerate(row):
                    u=neg|(((e+127)<<23)+(j<<s["mantissa_grid_step_bits"]))
                    got=f(u)
                    assert got==want,(fn,hex(u),hex(got),hex(want))
                    complete.update(struct.pack("<I",got))
                    count+=1
        finally:
            import _ctypes
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(lib._handle)
    assert count==2880
    return {"scope":"Fixed host reference calls only. No C candidate, target, scoring or gate.",
            "screen_sha256":sha(HERE/"screen.json"),"driver_sha256":sha(Path(__file__)),
            "kit":"5a32428ad4aa23bce737d50a738ace24ddeeed2e","ref_sha256":REF,
            "compiler":sp.check_output([cc,"--version"],text=True).splitlines()[0],"gcc_flags":args,
            "pairs":count,"rne_output_u32le_in_lane_order_sha256":complete.hexdigest()}


if __name__=="__main__":
    r=run()
    (HERE/"exact-control.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print("PASS",r)
