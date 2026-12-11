"""Local bounded pass, in the original workspace. No installation/network."""
from datetime import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]


def check():
    lines=(HERE/"SHA256SUMS").read_text(encoding="ascii").splitlines()
    for line in lines:
        digest,name=line.split("  ")
        assert sha256((HERE/name).read_bytes()).hexdigest()==digest,name
    print(f"SHA256 OK: {len(lines)} files")


def run():
    env=dict(os.environ,TEMP=str(HERE),TMP=str(HERE),TMPDIR=str(HERE),
             OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
    note={"start":datetime.now().astimezone().isoformat(),"python":sys.version,
          "os":platform.platform(),"cpu":platform.processor(),"passes":[]}
    for task in ("test.py","test.py flat","budget.py","budget.py flat","witness.py","audit.py"):
        start=time.monotonic()
        done=subprocess.run([sys.executable,"-B",*task.split()],cwd=HERE,env=env,
                            check=True,capture_output=True,timeout=45)
        if done.stderr:
            print(done.stderr.decode("ascii","replace"))
        seconds=round(time.monotonic()-start,3)
        print(task,seconds,flush=True)
        note["passes"].append({"command":task,"wall_seconds":seconds,
                               "stdout_sha256":sha256(done.stdout).hexdigest()})
    note["end"]=datetime.now().astimezone().isoformat()
    note["rules_sha256"]=sha256((ROOT/".runtime/eik-r01/RULES.md").read_bytes()).hexdigest()
    print(json.dumps(note,indent=2))


if __name__=="__main__":
    assert sys.argv[1:] in ([],["check"])
    check() if sys.argv[1:] else run()
