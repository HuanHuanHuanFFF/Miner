"""Compare every accepted +tanh word to the frozen, independent exact-c fallback."""
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parents[4] / ".runtime/eik-r01"
REF_SHA = "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
HDR_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--candidate", default="tanh-atlas")
    args = ap.parse_args()
    stem = args.candidate
    assert stem.startswith("tanh-") and Path(stem).name == stem
    src = HERE / (stem+".c")
    ref, hdr = (RUNTIME / x for x in ("template.c","eik.h"))
    meta = json.loads(src.with_suffix(".json").read_text())
    assert digest(ref) == REF_SHA and digest(hdr) == HDR_SHA
    assert digest(src) == meta["sha256"]
    cc = os.environ.get("CC", "gcc")
    flags = ["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrapv"]
    version = subprocess.check_output([cc,"--version"], text=True).splitlines()[0]
    driver = HERE / "tanh_verify.c"
    with tempfile.TemporaryDirectory(dir=HERE, prefix="tanh-host-") as work:
        tmp = Path(work)
        env = os.environ | {"TMP": work,"TEMP": work,"TMPDIR": work}
        ro, co = (tmp / n for n in ("reference.o","candidate.o"))
        exe = tmp / ("check.exe" if os.name == "nt" else "check")

        def run(*command):
            subprocess.run([str(x) for x in command],cwd=HERE,env=env,check=True,timeout=30)

        run(cc,*flags,"-include",hdr,"-Deik_tanh=exact_tanh","-c",ref,"-o",ro)
        run(cc,*flags,"-include",hdr,"-Wall","-Wextra","-Werror","-c",src,"-o",co)
        run(cc,*flags,"-Wall","-Wextra","-Werror",driver,co,ro,"-o",exe)
        start = perf_counter()
        result = subprocess.check_output([exe],cwd=HERE,env=env,timeout=175,text=True)
        data = json.loads(result)
        data["elapsed_exe_seconds"] = round(perf_counter()-start,3)
    data |= {"compiler": version,"flags": flags,"candidate_sha256": digest(src),
             "driver_sha256": digest(driver),"exact_c_sha256": REF_SHA,"header_sha256": HDR_SHA,
             "differences": 0,"scope": "every accepted word in the entire [0.5,1) positive binade; natural input order"}
    assert data["exact_c_comparisons"] + data["misses"] == data["domain_words"]
    text = json.dumps(data,indent=2)+"\n"
    (HERE / f"verify-{stem}.json").write_bytes(text.encode("ascii"))
    print(text, end="")


if __name__ == "__main__":
    main()
