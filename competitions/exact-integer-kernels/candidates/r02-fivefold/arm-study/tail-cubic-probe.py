import numpy as np,json,pathlib,mpmath as mp,runpy,contextlib,io
R=pathlib.Path('competitions/exact-integer-kernels/candidates/r02-fivefold/arm-study')
def bits(x): return np.asarray(x,dtype=np.float32).view(np.uint32)
def ulp(x):
 y=np.asarray(x,dtype=np.float32); return np.nextafter(y,np.float32(np.inf),dtype=np.float32).astype(float)-y.astype(float)
rows=[]
for p in [15,16,17]:
 for high in [4.,8.,16.]:
  w=np.arange(int(bits(.125)),int(bits(high)),1<<p,dtype=np.uint32)
  a=w.view(np.float32).astype(float); b=(w+(1<<p)).view(np.float32).astype(float); c=(a+b)/2; h=(b-a)/2
  nodes=np.cos(np.pi*(np.arange(4)+.5)/4)
  vals=1/(1+np.exp(c[:,None]+h[:,None]*nodes))
  co=np.linalg.solve(np.vander(nodes,4,increasing=True),vals.T).T
  u=np.linspace(-1,1,129)
  x=c[:,None]+h[:,None]*u
  ref=1/(1+np.exp(x)); pred=co@np.vander(u,4,increasing=True).T
  rows.append({'range':[.125,high],'word_stride_power':p,'rows':len(w),'bytes_4x32':len(w)*16,'max_sampled_error_ulp':float((np.abs(pred-ref)/ulp(ref)).max())})
with contextlib.redirect_stdout(io.StringIO()): d=runpy.run_path(str(R/'integer-cell-probe.py'))
wrong=np.flatnonzero(d['pred']!=d['ref']); chosen=wrong[np.linspace(0,len(wrong)-1,128).astype(int)]
mp.mp.dps=80
verified=0
for i in chosen:
 xx=mp.mpf(float(d['x'][i])); exact=1/(1+mp.exp(-xx)); mid=int(bits(float(exact)))
 if mid==int(d['ref'][i]) and int(d['pred'][i])!=mid: verified+=1
out={'negative_sigmoid_cubic_cells':rows,'mpmath_80dps_integer_probe_disagreement_confirmation':{'selected':len(chosen),'confirmed':verified},'limits':['129 points per cell; not a supremum bound','cubic coefficients not quantized','MPFR/exact-c/fullcheck not run; mpmath used only to cross-check 128 disagreements']}
(R/'tail-cubic-results.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
