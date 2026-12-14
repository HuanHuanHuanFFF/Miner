"""Reproduce and retain the unsupported-binade research-tool failure exactly."""
import base64,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent;RT=ROOT.parents[4]/'.runtime/eik-r03-inverse'
exe=RT/'fixed_curvature.exe';source=RT/'tanh-residue256.bin'
args=[str(exe),str(source),'0x3f000000','6',str(RT/'tanh-residue256-failure-recheck-witness.csv'),str(RT/'tanh-residue256-failure-recheck-summary.csv')]
r=subprocess.run(args,capture_output=True);assert r.returncode!=0 and b'unsupported large curvature' in r.stderr
original=[RT/f'tanh-residue256-{suffix}.csv' for suffix in ('witness','summary')]
out={'status':'EXPECTED_RESEARCH_TOOL_FAILURE','returncode':r.returncode,'arguments':args,
     'stdout_base64':base64.b64encode(r.stdout).decode(),'stderr_base64':base64.b64encode(r.stderr).decode(),
     'stderr_text':r.stderr.decode('ascii'),'reason':'the original cell50 crosses an output binade; the tool requires |curvature|<1 for its exponent-tail shortcut',
     'disposition':'retain original partial output; skip the whole crossing cell in the separately named fixed-binade experiment',
     'hashes':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [exe,source,*original]}}
(RT/'tanh-residue256-failure.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2))
