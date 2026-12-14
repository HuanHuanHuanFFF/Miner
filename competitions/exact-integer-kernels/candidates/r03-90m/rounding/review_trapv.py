"""Extra host review with GCC signed-overflow traps; not a UBSan/ASan substitute."""
import ctypes,hashlib,json,os,pathlib,shutil,subprocess,time
import numpy as np
R=pathlib.Path(__file__).resolve().parent;T=R.parents[4]/'.runtime/eik-r03-rounding'
command=['gcc','-O2','-ftrapv','-shared',str(R/'u32_bulk.c'),'-o',str(T/'u32-trap.dll')]
process=subprocess.run(command,capture_output=True)
(R/'trapv-build.stdout.txt').write_bytes(process.stdout);(R/'trapv-build.stderr.txt').write_bytes(process.stderr)
assert process.returncode==0,process.stderr
compiler_directory=pathlib.Path(shutil.which('gcc')).parent
dependency_directory=os.add_dll_directory(str(compiler_directory))
lib=ctypes.CDLL(str((T/'u32-trap.dll').resolve()));f=lib.u32_bulk
f.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p];f.restype=None
n=1<<19;arrays=[np.empty(n,dtype=np.uint32) for _ in range(3)];digest=hashlib.sha256();begin=time.monotonic()
for start in range(0x3e000000,0x41800000,n):
    f(start,n,*[v.ctypes.data for v in arrays])
    for v in arrays:digest.update(v.tobytes())
expected=json.loads((R/'u32-replay.json').read_text())['candidate_output_sha256']
assert digest.hexdigest()==expected,(digest.hexdigest(),expected)
out={'status':'PASS','review':'GCC -ftrapv signed-overflow checks over the complete covered domain',
     'words_per_mapping':0x03800000,'output_mappings':3,'seconds':time.monotonic()-begin,
     'output_sha256':digest.hexdigest(),'matches_frozen_output':True,
     'source_sha256':hashlib.sha256((R/'shared_tail_u32.c').read_bytes()).hexdigest(),
     'dll_sha256':hashlib.sha256((T/'u32-trap.dll').read_bytes()).hexdigest(),'compiler_command':command,
     'dependency_directory':str(compiler_directory),
     'limits':['-ftrapv is not UBSan or ASan and does not check all undefined behavior',
               'same Windows host; no official target or full-function acceptance claim']}
(R/'trapv-review.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
