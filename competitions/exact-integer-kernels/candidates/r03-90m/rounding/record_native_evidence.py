"""Capture exact bytes/hashes of the already completed local build evidence."""
import hashlib,json,os,pathlib,platform,shutil,subprocess,winreg
R=pathlib.Path(__file__).resolve().parent
ROOT=R.parents[4];T=ROOT/'.runtime'/'eik-r03-rounding'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
gcc=pathlib.Path(shutil.which('gcc'));size=gcc.with_name('size.exe')
out={'compiler_path':str(gcc),'compiler_sha256':sha(gcc),
     'flags':['-O2','-std=c11','-ffreestanding','-fno-builtin','-ftrivial-auto-var-init=zero','-fno-unwind-tables'],
     'host':platform.platform(),'logical_processors':os.environ.get('NUMBER_OF_PROCESSORS'),
     'official_prelude_sha256':sha(ROOT/'.runtime/eik-r01/eik.h'),
     'candidate_sha256':sha(R/'entry.c'),'files':{},'commands':[]}
with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'HARDWARE\DESCRIPTION\System\CentralProcessor\0') as key:
    out['processor']=winreg.QueryValueEx(key,'ProcessorNameString')[0]
for tag,command in [('compiler-version',[str(gcc),'--version']),
                    ('section-sizes',[str(size),'-A']+[str(T/(name+'-'+str(sel)+'.o')) for sel in [0,1] for name in ['baseline','candidate']])]:
    p=subprocess.run(command,capture_output=True)
    (R/(tag+'.stdout.txt')).write_bytes(p.stdout);(R/(tag+'.stderr.txt')).write_bytes(p.stderr)
    out['commands'].append({'argv':command,'returncode':p.returncode,'stdout_sha256':sha(R/(tag+'.stdout.txt')),'stderr_sha256':sha(R/(tag+'.stderr.txt'))})
for sel in [0,1]:
    for stem,suffix in [('baseline','.o'),('candidate','.o'),('pair','.dll')]:
        p=T/(stem+'-'+str(sel)+suffix)
        out['files'][p.name]={'bytes':p.stat().st_size,'sha256':sha(p)}
input_bytes=(T/'paired-inputs.npz').read_bytes()
(R/'paired-inputs.npz').write_bytes(input_bytes)
out['input_archive_sha256']=sha(R/'paired-inputs.npz')
out['sizes_text_plus_rdata']={'selector0':{'baseline':25392,'candidate':61824},'selector1':{'baseline':20816,'candidate':57264}}
out['limits']=['native x64 PE section sizes are only screening evidence; official target caps UNKNOWN',
               'the candidate and baseline source selector was forced explicitly for same-host comparisons']
(R/'native-build-evidence.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
