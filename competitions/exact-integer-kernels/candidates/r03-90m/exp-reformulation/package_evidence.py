"""Hash this role's reproducible sources and retained evidence, without Git."""
import argparse,hashlib,json,platform,subprocess
from datetime import datetime,timezone,timedelta
from pathlib import Path
import numpy,mpmath

HERE=Path(__file__).resolve().parent
ROOT=Path.cwd().resolve()
EXPECTED=ROOT/'competitions/exact-integer-kernels/candidates/r03-90m/exp-reformulation'
assert HERE==EXPECTED.resolve()
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--complete',action='store_true')
args=parser.parse_args()
now=datetime.now(timezone.utc)
deadline=datetime(2026,12,10,11,0,44,tzinfo=timezone.utc)
prior=json.loads((HERE/'evidence-manifest.json').read_text()) if (HERE/'evidence-manifest.json').exists() else {}
completed=prior.get('execution_end_utc')
if args.complete:
    assert now>=deadline, 'The common round deadline has not yet elapsed.'
    completed=completed or now.isoformat()
    readme=HERE/'README.md'
    text=readme.read_text()
    text=text.replace('19:00:44; this page is an interim report.',
                      '19:00:44. Actual closeout: '+datetime.fromisoformat(completed).astimezone(timezone(timedelta(hours=8))).isoformat()+'.')
    readme.write_text(text)

def entry(p):
    raw=p.read_bytes()
    return {'path':p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p),
            'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

files=[entry(p) for p in sorted(HERE.rglob('*')) if p.is_file()
       and p.name!='evidence-manifest.json' and '__pycache__' not in p.parts]
references=[]
for name in ['.runtime/eik-r01/eik.h','.runtime/eik-r01/template.c',
             '.runtime/eik-r01/reference.o',
             '.runtime/eik-r03-exp/parent-0.o','.runtime/eik-r03-exp/parent-1.o',
             '.runtime/eik-r03-exp/probe.c','.runtime/eik-r03-exp/split32.c',
             '.runtime/eik-r03-exp/fused.c','.runtime/eik-r03-exp/fused-single.c',
             '.runtime/eik-r03-exp/fused-unsigned.c','.runtime/eik-r03-exp/canonical.c',
             '.runtime/eik-r03-exp/canonical-q32.c','.runtime/eik-r03-exp/value-tables.c',
             '.runtime/eik-r03-exp/integer-value-tables.c',
             '.runtime/eik-r03-exp/integer-canonical-lookup.c',
             '.runtime/eik-r03-exp/integer-canonical-entry.c',
             '.runtime/eik-r03-exp/integer-canonical-lookup.o',
             '.runtime/eik-r03-exp/integer-entry0.o',
             '.runtime/eik-r03-exp/integer-canonical-verify0.exe',
             '.runtime/eik-r03-exp/integer-canonical-verify1.exe',
             '.runtime/eik-r03-exp/integer-canonical-ubtrap.exe',
             '.runtime/eik-r03-exp/integer-entry-verify0.exe',
             'competitions/exact-integer-kernels/candidates/r03-90m/rounding/exp-canonical-review.json',
             'competitions/exact-integer-kernels/candidates/r03-90m/rounding/review_exp_canonical.py',
             'competitions/exact-integer-kernels/candidates/r03-90m/analysis/assembly/unsigned.cpp',
             'competitions/exact-integer-kernels/candidates/r03-90m/analysis/assembly/unsigned-rv32im.s',
             'competitions/exact-integer-kernels/candidates/r03-90m/analysis/assembly/unsigned-thumbv6m.s']:
    path=ROOT/name
    if path.is_file():references.append(entry(path))
parent=Path('E:/Download/entry.c')
if parent.is_file():references.append(entry(parent))
compiler=Path('D:/CLion/CLion 2025.1.1/bin/mingw/bin/gcc.exe')
if compiler.is_file():references.append(entry(compiler))
out={'created_utc':now.isoformat(),'status':'research only; completed role inventory' if completed else 'research only; interim inventory',
     'execution_end_utc':completed,
     'role_start_beijing':'2026-12-10 approximately 17:32','common_deadline_beijing':'2026-12-10T19:00:44+08:00',
     'platform':platform.platform(),'python':platform.python_version(),
     'dependency_versions':{'numpy':numpy.__version__,'mpmath':mpmath.__version__},
     'processor':platform.processor(),
     'authority':'owned directories only; no Git/CI/upload/submission by this role',
     'ci_occupancy':0,'tokens':'UNKNOWN','cached_input_tokens':'UNKNOWN',
     'limits':['Target assembly screens are coordinator-owned static Clang 22.1 experiments, not official retired-instruction scoring.',
               'No full official gate, all-target execution or fresh score was run.'],
     'files':files,'external_references':references}
(HERE/'evidence-manifest.json').write_text(json.dumps(out,indent=2))
print(json.dumps({'files':len(files),'retained_bytes':sum(f['bytes'] for f in files),'external_references':len(references)},indent=2))
