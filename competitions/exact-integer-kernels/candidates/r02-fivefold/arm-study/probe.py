import numpy as np,json,math,pathlib
R=pathlib.Path('competitions/exact-integer-kernels/candidates/r02-fivefold/arm-study')
rng=np.random.default_rng(6612026)
def f32(x): return np.asarray(x,dtype=np.float32)
def bits(x): return f32(x).view(np.uint32)
def ulp(x):
    y=f32(x); return (np.nextafter(y,np.float32(np.inf),dtype=np.float32).astype(float)-y.astype(float))
n=1000000
x=f32(rng.normal(0,3,n)).astype(float)
s=1/(1+np.exp(-x)); ref=bits(s)
a=f32((f32(np.tanh(x/2)).astype(float)+1)/2)
identity={'sigmoid_from_rounded_tanh':{'samples':n,'mismatches':int(np.sum(bits(a)!=ref))}}
y=f32(rng.normal(0,1,n)).astype(float)
t=np.tanh(y); tr=bits(t)
b=f32(2*f32(1/(1+np.exp(-2*y))).astype(float)-1)
identity['tanh_from_rounded_sigmoid']={'samples':n,'mismatches':int(np.sum(bits(b)!=tr))}
for q in [31,35,39,43]:
    raw=np.rint(np.tanh(x/2)*2.**q)
    pred=(raw/2.**q+1)/2
    lo=f32(pred-2.**(-q-2)); hi=f32(pred+2.**(-q-2))
    ambiguous=bits(lo)!=bits(hi)
    identity['sigmoid_via_tanh_q'+str(q)]={'mismatches':int(np.sum(bits(pred)!=ref)),'interval_fallback':int(ambiguous.sum()),'outside_interval_disagreements':int(np.sum((bits(pred)!=ref)&~ambiguous))}
rows=[]
# Exact float-word cells. Fit function value in degree-2 Chebyshev interpolation.
# Relative ulp errors are sampled with 129 locations per cell, not certified.
for name,fn,lo,hi in [('tanh',np.tanh,0.125,8.),('sigmoid+',lambda z:1/(1+np.exp(-z)),0.125,16.),('sigmoid-',lambda z:1/(1+np.exp(z)),0.125,16.)]:
  for p in [15,16,17,18]:
    start=int(bits(lo)); end=int(bits(hi)); step=1<<p
    w=np.arange(start,end,step,dtype=np.uint32)
    a=w.view(np.float32).astype(float); b=(w+step).view(np.float32).astype(float)
    c=(a+b)/2; h=(b-a)/2; r=math.sqrt(3)/2
    v0=fn(c); vp=fn(c+h*r); vm=fn(c-h*r)
    c1=(vp-vm)/(2*r); c2=(vp+vm-2*v0)/(2*r*r)
    u=np.linspace(-1,1,129)
    exact=fn(c[:,None]+h[:,None]*u)
    pred=v0[:,None]+c1[:,None]*u+c2[:,None]*u*u
    err=np.abs(pred-exact)/ulp(exact)
    rows.append({'function':name,'cell_bits':p,'cells':len(w),'table_bytes_3x32':len(w)*12,'max_sampled_error_ulp':float(err.max()),'p99_sampled_error_ulp':float(np.quantile(err,.99))})
out={'seed':6612026,'identity':identity,'quadratic_cells':rows,'limits':['binary64 transcendental reference only; not MPFR or official exact-c','sampled error values are not proof bounds','quadratic coefficients not yet quantized to integer C implementation','no full gate, target retired instruction count, or overall score']}
(R/'probe-results.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
