import numpy as np,json,pathlib
R=pathlib.Path('competitions/exact-integer-kernels/candidates/r02-fivefold/arm-study')
rng=np.random.default_rng(6612027)
def bits(a):return np.asarray(a,dtype=np.float32).view(np.uint32)
lo=int(bits(.125)); hi=int(bits(16.)); step=1<<16
w=np.arange(lo,hi,step,dtype=np.uint32); a=w.view(np.float32).astype(float); b=(w+step).view(np.float32).astype(float); c=(a+b)/2; h=(b-a)/2
f=lambda x:1/(1+np.exp(-x)); r=np.sqrt(3)/2
v0=f(c); vp=f(c+h*r); vm=f(c-h*r)
A=(vp-vm)/(2*r)*2.**32/32768
B=np.rint((v0-.5)*2.**32).astype(np.int64)
AH=np.floor(A).astype(np.int64); AL=np.rint((A-AH)*65536).astype(np.int64)
C=np.rint((vp+vm-2*v0)/(2*r*r)*2.**32).astype(np.int64)
x=np.asarray(np.abs(rng.normal(0,3,1000000)),dtype=np.float32); x=x[(x>=.125)&(x<16)]
z=bits(x); idx=((z-lo)>>16).astype(np.int64); t=(z&65535).astype(np.int64)-32768
linhi=AH[idx]*t; linlo=AL[idx]*t; square=t*t; quad=C[idx]*(square>>14)
y=B[idx]+linhi+(linlo>>16)+(quad>>16)
ref=bits(f(x.astype(float))); pred=(0x3f000000+((y+128)>>8)).astype(np.uint32)
error=(y/2.**32+.5-f(x.astype(float)))*2.**24
out={'seed':6612027,'samples':len(x),'function':'positive sigmoid, x in [0.125,16), abs N(0,3)','rows':len(w),'table_bytes_12_per_row':len(w)*12,'integer_multiplies_per_cell':4,'max_sample_error_ulp':float(np.abs(error).max()),'rounding_disagreements':int(np.sum(pred!=ref)),'product_extrema':{'linear_hi':[int(linhi.min()),int(linhi.max())],'linear_lo':[int(linlo.min()),int(linlo.max())],'square':[int(square.min()),int(square.max())],'quadratic':[int(quad.min()),int(quad.max())]},'coefficient_extrema':{'AH':[int(AH.min()),int(AH.max())],'AL':[int(AL.min()),int(AL.max())],'C':[int(C.min()),int(C.max())]},'limitations':['float64 reference and sampled points only','no certified error bound or fallback','positive half only; coefficient path omits signed tails and special cases','no target codegen or instruction count']}
(R/'integer-cell-results.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
