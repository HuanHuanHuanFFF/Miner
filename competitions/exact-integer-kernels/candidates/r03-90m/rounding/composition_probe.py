"""Shared extended logistic-tail representation, exhaustive numeric probe.

Three outputs are derived from the same *unrounded* p(z): p, 1-p, 1-2p.
No rounded binary32 composition is used. All words in the domain are scanned.
"""
import argparse,hashlib,json,math,pathlib,time
import numpy as np
R=pathlib.Path(__file__).resolve().parent
def words(v):return np.asarray(v,dtype=np.float32).view(np.uint32)
def run(degree, guard, adaptive):
    start,stop=int(words(.125)),int(words(16.))
    ranges=[]
    for exponent in range(-3,4):
        p=min(16,17-exponent) if adaptive else 16
        lo=int(words(2.**exponent)); hi=int(words(2.**(exponent+1)))
        for w in range(lo,hi,1<<p):ranges.append((w,p))
    ws=np.array([r[0] for r in ranges],dtype=np.uint32)
    ps=np.array([r[1] for r in ranges],dtype=np.int64)
    strides=(1<<ps).astype(np.uint32)
    a=ws.view(np.float32).astype(float);b=(ws+strides).view(np.float32).astype(float)
    centers=(a+b)/2; h=(b-a)/2
    nodes=np.cos((np.arange(degree+1)+.5)*math.pi/(degree+1))
    vals=1/(1+np.exp(centers[:,None]+h[:,None]*nodes))
    coeff=vals@np.linalg.inv(np.vander(nodes,degree+1,increasing=True)).T
    exponents=np.frexp(1/(1+np.exp(centers)))[1]-1
    ulps=np.ldexp(np.ones(len(ws)),exponents-23)
    coeff=np.rint(coeff/ulps[:,None]*2.**guard)/2.**guard
    out={k:{'disagreements':0,'max_abs_output_ulp_error':0.,'first_disagreements':[]} for k in ['p','1-p','1-2p']}
    union=0;begin=time.monotonic()
    for first in range(start,stop,1<<18):
        w=np.arange(first,min(stop,first+(1<<18)),dtype=np.uint32)
        x=w.view(np.float32).astype(float)
        i=np.searchsorted(ws,w,side='right')-1
        t=((w-ws[i]).astype(float)-strides[i].astype(float)/2)/(strides[i]/2)
        pred=coeff[i,degree]
        for d in range(degree-1,-1,-1):pred=pred*t+coeff[i,d]
        pred*=ulps[i]
        exact=1/(1+np.exp(x))
        badunion=np.zeros(len(w),dtype=np.bool_)
        for key,mult,offset in [('p',1.,0.),('1-p',-1.,1.),('1-2p',-2.,1.)]:
            y=mult*pred+offset
            if key=='p':ref=exact
            elif key=='1-p':ref=1/(1+np.exp(-x))
            else:ref=np.tanh(x/2)
            refbits=words(ref);predbits=words(y)
            bad=np.flatnonzero(predbits!=refbits)
            badunion[bad]=True
            stat=out[key];stat['disagreements']+=len(bad)
            refexp=np.frexp(ref)[1]-1
            errors=np.abs(y-ref)*np.ldexp(np.ones(len(ref)),23-refexp)
            stat['max_abs_output_ulp_error']=max(stat['max_abs_output_ulp_error'],float(errors.max()))
            for j in bad[:max(0,32-len(stat['first_disagreements']))]:
                stat['first_disagreements'].append({'z_word':hex(int(w[j])),'expected_word':hex(int(refbits[j])),'predicted_word':hex(int(predbits[j]))})
        union+=int(badunion.sum())
    return {'degree':degree,'guard':guard,'adaptive':adaptive,'rows':len(ws),
            'table_bytes_4_per_coeff':len(ws)*(degree+1)*4,
            'inputs':stop-start,'domain_z':[.125,16.],
            'shared_exceptions_union':union,'exceptions_4bytes':union*4,'seconds':time.monotonic()-begin,
            'coeff_max_abs_guard_scaled':np.max(np.abs(coeff)*2.**guard,axis=0).tolist(),'outputs':out}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--degree',type=int,default=3);ap.add_argument('--guard',type=int,default=16);ap.add_argument('--adaptive',action='store_true');ap.add_argument('--out',default='composition-results.json');a=ap.parse_args()
    out={'source_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
         'status':'numerical feasibility only; not integer implementation or full correctness proof',
         'result':run(a.degree,a.guard,a.adaptive)}
    (R/a.out).write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
