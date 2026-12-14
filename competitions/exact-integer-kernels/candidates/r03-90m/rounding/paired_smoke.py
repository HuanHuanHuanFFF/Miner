"""Same-host paired discovery smoke: raw timings are not target score evidence."""
import ctypes,hashlib,json,pathlib,platform,time
import numpy as np
R=pathlib.Path(__file__).resolve().parent
T=R.parents[4]/'.runtime'/'eik-r03-rounding'
SEED=661203104
rng=np.random.default_rng(SEED)
N=65536
names=['sigmoid','tanh','exp']
typical={name:np.asarray(rng.normal(0,1 if name=='tanh' else 3,N),dtype=np.float32) for name in names}
signs=rng.random(N)<.8
typical['exp'][signs]=-np.abs(typical['exp'][signs])
uniform=rng.integers(0,1<<32,N,dtype=np.uint32)
anchors=[0,0x80000000,0x3e000000,0x41800000,0x3d800000,0x41000000,
         0xbe000000,0xc1800000,0xbd800000,0xc1000000,0x7f800000,0xff800000,
         0x7fc00000,0x7fffffff,0x007fffff,0x00800000,0x42b17218,0xc2cff1b5]
boundaries=np.concatenate([(np.arange(-1024,1024,dtype=np.int64)+a).astype(np.uint32) for a in anchors])
np.savez_compressed(T/'paired-inputs.npz',uniform=uniform,boundaries=boundaries,**{name:values.view(np.uint32) for name,values in typical.items()})
out={'seed':SEED,'host':platform.platform(),'processor':platform.processor(),
     'clock':'Python perf_counter_ns around precompiled native bulk calls',
     'semantics':'two same-host parent selector builds; neither is an emulated target benchmark',
     'source_sha256':hashlib.sha256((R/'entry.c').read_bytes()).hexdigest(),
     'input_archive_sha256':hashlib.sha256((T/'paired-inputs.npz').read_bytes()).hexdigest(),
     'inputs':{},'checks':[],'timings':[],'summaries':[]}
for sel in [0,1]:
    lib=ctypes.CDLL(str((T/('pair-%d.dll'%sel)).resolve()))
    check=lib.differential
    check.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p]
    check.restype=ctypes.c_uint32
    for kind,name in enumerate(names):
        for group,words in [('typical',typical[name].view(np.uint32)),('uniform',uniform),('boundaries',boundaries)]:
            key=name+'/'+group
            out['inputs'][key]={'n':len(words),'sha256':hashlib.sha256(words.tobytes()).hexdigest()}
            first,old,new=ctypes.c_uint32(),ctypes.c_uint32(),ctypes.c_uint32()
            count=int(check(words.ctypes.data,len(words),kind,ctypes.byref(first),ctypes.byref(old),ctypes.byref(new)))
            out['checks'].append({'selector':sel,'function':name,'group':group,'mismatches':count,'first_word':hex(first.value),'old':hex(old.value),'new':hex(new.value)})
            assert count==0,out['checks'][-1]
            times={'old':[],'new':[]}
            funcs={tag:getattr(lib,'bench_'+tag+'_'+name) for tag in times}
            for f in funcs.values():f.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_uint32];f.restype=ctypes.c_uint32
            # One warm-up, then alternating order with all observations retained.
            for f in funcs.values():f(words.ctypes.data,len(words),2)
            for pair in range(6):
                order=['old','new'] if pair%2==0 else ['new','old']
                for tag in order:
                    begin=time.perf_counter_ns();checksum=int(funcs[tag](words.ctypes.data,len(words),32));elapsed=time.perf_counter_ns()-begin
                    times[tag].append(elapsed)
                    out['timings'].append({'selector':sel,'function':name,'group':group,'pair':pair,'order':order,'variant':tag,'calls':len(words)*32,'elapsed_ns':elapsed,'checksum':checksum})
            ratios=[n/o for n,o in zip(times['new'],times['old'])]
            out['summaries'].append({'selector':sel,'function':name,'group':group,'paired_new_over_old':ratios,'median_ratio':float(np.median(ratios))})
            print(sel,name,group,'median new/old',float(np.median(ratios)),flush=True)
    (R/'paired-smoke.json').write_text(json.dumps(out,indent=2))
out['limitations']=['wall clock on x86_64 Windows is not retired instructions on RV32/Thumb',
                    'discovery smoke is not independent frozen confirmation or the official full gate',
                    'all raw samples retained; host scheduling noise is not removed']
(R/'paired-smoke.json').write_text(json.dumps(out,indent=2))
