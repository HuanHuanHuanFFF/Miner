"""Probe exact rounding-bin feasibility for free real quadratic coefficients.

Remez only proposes a certificate. The decision is made by exact Fraction
arithmetic: four-point annihilation proves infeasibility, or a rational
polynomial is evaluated at EVERY point to prove closed-strip feasibility.
No claim about a finite-width C evaluator is made.
"""
import argparse
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import time
import numpy as np

def solve_exact(ids, ys):
    a=[[Fraction(1),Fraction(i),Fraction(i*i),Fraction((-1)**j),Fraction(int(ys[i])-int(ys[0]))] for j,i in enumerate(ids)]
    for k in range(4):
        if not a[k][k]:
            q=next(q for q in range(k+1,4) if a[q][k]);a[k],a[q]=a[q],a[k]
        z=a[k][k];a[k]=[v/z for v in a[k]]
        for j in range(4):
            if j!=k:
                z=a[j][k];a[j]=[u-z*v for u,v in zip(a[j],a[k])]
    return [a[j][-1] for j in range(4)]

def certificate(ids, ys):
    weights=[Fraction(1,math.prod(i-j for j in ids if i!=j)) for i in ids]
    e=abs(sum(w*int(ys[i]) for w,i in zip(weights,ids)))/sum(map(abs,weights))
    result={'indices':[int(i) for i in ids],'values':[int(ys[i]) for i in ids],
            'minimax_lower_bound_num':e.numerator,'minimax_lower_bound_den':e.denominator,
            'minimax_lower_bound_float':float(e)}
    if e>Fraction(1,2):
        return result|{'verdict':'INFEASIBLE_EXACT'}
    p=solve_exact(ids,ys)[:3]
    den=math.lcm(*(z.denominator for z in p));co=[int(z*den) for z in p]
    y0=int(ys[0]);maxabs=0
    for i,y in enumerate(ys):
        d=abs((co[2]*i+co[1])*i+co[0]-(int(y)-y0)*den)
        if d>maxabs:maxabs=d
        if 2*d>den:return result|{'verdict':'UNRESOLVED'}
    return result|{'verdict':'FEASIBLE_CLOSED_STRIPS_EXACT','coefficient_numerators':co,
                   'coefficient_denominator':den,'max_error_num':maxabs,'max_error_den':den}

def remez(ys):
    if len(ys)<=3:
        c2=Fraction(int(ys[2])-2*int(ys[1])+int(ys[0]),2) if len(ys)==3 else Fraction(0)
        c1=Fraction(int(ys[1])-int(ys[0]))-c2 if len(ys)>=2 else Fraction(0)
        p=[Fraction(0),c1,c2];den=math.lcm(*(z.denominator for z in p))
        return {'indices':list(range(len(ys))),'values':[int(v) for v in ys],
                'minimax_lower_bound_num':0,'minimax_lower_bound_den':1,'minimax_lower_bound_float':0.,
                'verdict':'FEASIBLE_CLOSED_STRIPS_EXACT','coefficient_numerators':[int(z*den) for z in p],
                'coefficient_denominator':den,'max_error_num':0,'max_error_den':den,'iterations':0}
    n=len(ys);x=np.linspace(-1,1,n);y=ys.astype(np.float64)-float(ys[0])
    ids=[0,n//3,2*n//3,n-1];seen=set();best=None
    for iteration in range(200):
        key=tuple(ids)
        if key in seen:break
        seen.add(key)
        mat=np.array([[1,x[i],x[i]*x[i],(-1)**j] for j,i in enumerate(ids)])
        try:c=np.linalg.solve(mat,y[ids])
        except np.linalg.LinAlgError:break
        err=y-((c[2]*x+c[1])*x+c[0]);new=int(np.argmax(np.abs(err)))
        if abs(c[3])>.5+1e-10 or abs(err[new])<=abs(c[3])+1e-9:
            best=certificate(ids,ys)
            if best['verdict']!='UNRESOLVED':return best|{'iterations':iteration+1}
        if new in ids:break
        s=err[new]>=0
        if new<ids[0]:
            if s==(err[ids[0]]>=0):ids[0]=new
            else:ids=[new]+ids[:-1]
        elif new>ids[-1]:
            if s==(err[ids[-1]]>=0):ids[-1]=new
            else:ids=ids[1:]+[new]
        else:
            j=next(j for j in range(3) if ids[j]<new<ids[j+1])
            if s==(err[ids[j]]>=0):ids[j]=new
            else:ids[j+1]=new
    return (best or certificate(ids,ys))|{'iterations':len(seen)}

def main():
    p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--start-word',type=lambda s:int(s,0),default=0x3f000000)
    p.add_argument('--seed',type=int,default=66120261210);p.add_argument('--samples',type=int,default=16)
    a=p.parse_args();data=np.memmap(a.data,dtype='<u4',mode='r');rng=np.random.default_rng(a.seed)
    results=[];start=time.perf_counter()
    for power in [11,12,13,14,15,16,17]:
        size=1<<power;cells=len(data)//size
        ids=sorted(rng.choice(cells,min(a.samples,cells),replace=False))
        for cell in ids:
            begin=int(cell)*size;cert=remez(data[begin:begin+size])
            results.append({'word_start':f'{a.start_word+begin:08x}','cell_bits':power,
                            'word_count':size,**cert})
        group=results[-len(ids):]
        print(json.dumps({'cell_bits':power,'sampled_cells':len(ids),
                          'verdicts':{v:sum(r['verdict']==v for r in group) for v in sorted({r['verdict'] for r in group})},
                          'min_lower_bound':min(r['minimax_lower_bound_float'] for r in group),
                          'max_lower_bound':max(r['minimax_lower_bound_float'] for r in group)}),flush=True)
    out={'data_file':str(a.data),'data_sha256':hashlib.sha256(a.data.read_bytes()).hexdigest(),
         'seed':a.seed,'cpu_wall_seconds':time.perf_counter()-start,'results':results,
         'limits':['sampled cells, not a global partition lower bound','free rational coefficients, no fixed-width evaluation',
                   'input outputs are public #50 EIK_SEL=0','closed rounding strips relax ties-to-even']}
    a.output.write_text(json.dumps(out,indent=2),encoding='utf-8')

if __name__=='__main__':main()
