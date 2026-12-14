"""Independent exact-arithmetic audit of dyadic-curvature certificates."""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import numpy as np

def signed_digit_weight(n):
    result=0
    while n:
        if n&1:
            result+=1;n+=-1 if n&3==1 else 1
        n>>=1
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('witness',type=Path)
    p.add_argument('summary',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--start-word',type=lambda s:int(s,0),default=0x3f000000);p.add_argument('--bits',type=int,default=14)
    p.add_argument('--max-popcount',type=int,default=1)
    p.add_argument('--signed-digits',action='store_true')
    a=p.parse_args();data=np.memmap(a.data,dtype='<u4',mode='r');n=1<<a.bits;h=(n>>1)-1
    groups=defaultdict(list)
    for row in csv.DictReader(a.witness.open()):groups[int(row['word'],16)].append(row)
    from bisect import bisect_left
    weight=signed_digit_weight if a.signed_digits else int.bit_count
    numerators=[u for u in range(1,1<<16,2) if weight(u)<=a.max_popcount]
    family=sorted({F(s*u,1<<q) for u in numerators for q in range(66) for s in (-1,1)})
    passes=failed=checked=allwords=0;complete=[]
    for row in csv.DictReader(a.summary.open()):
        word=int(row['word'],16);ys=data[word-a.start_word:word-a.start_word+n]
        assert len(ys)==n
        second=int(ys[0])+int(ys[2*h])-2*int(ys[h]);lo=F(second-2,2*h*h);hi=F(second+2,2*h*h)
        assert lo>-1 and hi<1
        contradiction=False
        for w in groups[word]:
            li,lj,ui,uj=[int(w[k]) for k in ('li','lj','ui','uj')]
            assert 0<=li<lj<n and 0<=ui<uj<n
            for key,index in [('yli',li),('ylj',lj),('yui',ui),('yuj',uj)]:assert int(w[key])==int(ys[index])
            aa=F(int(w['sign']),1<<int(w['q']));assert lo<=aa<=hi
            b=F(int(ys[lj])-int(ys[li])-1,lj-li)-F(int(ys[uj])-int(ys[ui])+1,uj-ui)
            c=li+lj-ui-uj;assert b>aa*c
            if c:
                bound=b/c;assert bound==F(int(w['bound_num']),int(w['bound_den']))
                assert int(w['direction'])==(1 if c>0 else -1)
                if c>0:lo=max(lo,bound)
                else:hi=min(hi,bound)
            else:
                assert int(w['direction'])==0;assert b>0;contradiction=True;lo=F(1);hi=F(0)
            checked+=1
        assert lo==F(int(row['lower_num']),int(row['lower_den']))
        assert hi==F(int(row['upper_num']),int(row['upper_den']))
        if row['verdict']=='NO_DYADIC_CURVATURE':
            assert not(lo<=0<=hi)
            candidate=bisect_left(family,lo);assert candidate==len(family) or family[candidate]>hi
            # Exact nonzero witness ratios have integer numerator and denominator
            # magnitude < 2*n^3. This covers every smaller untested dyadic.
            assert lo>hi or lo>=F(1,2*n**3) or hi<=-F(1,2*n**3)
            failed+=1
        else:
            s,q=int(row['sign']),int(row['q']);aa=F(s,1<<q);assert lo<=aa<=hi
            assert s==0 or (abs(s)<65536 and abs(s)%2 and weight(abs(s))<=a.max_popcount)
            ln,ld=int(row['feasible_slope_num']),int(row['feasible_slope_den']);scale=1<<q
            lower=None;upper=None;y0=int(ys[0])
            for i,y in enumerate(ys):
                z=2*((int(y)-y0)*scale-s*i*i)*ld-2*ln*i
                low=z-scale*ld;high=z+scale*ld
                lower=low if lower is None else max(lower,low)
                upper=high if upper is None else min(upper,high)
            assert lower<=upper
            passes+=1;allwords+=n
        complete.append({'word':word,'lo':lo,'hi':hi})
    assert passes+failed==len(data)//n
    # Necessary screen for a few shift/add curvature families using the same
    # certified outer intervals. A surviving value is NOT proof of feasibility.
    sparse={}
    for ones in (1,2,3):
        numerators=[u for u in range(1,1<<16,2) if weight(u)<=ones]
        grid=sorted({F(s*u,1<<q) for u in numerators for q in range(66) for s in (-1,1)})
        remain=0
        for c in complete:
            k=bisect_left(grid,c['lo'])
            remain+=int(c['lo']<=0<=c['hi'] or (k<len(grid) and grid[k]<=c['hi']))
        sparse[str(ones)]={'odd_numerator_bits':16,'max_popcount':ones,'cells_not_excluded':remain,
                           'note':'necessary interval screen only; not an all-input feasibility pass'}
    out={'status':'PASS','cells':passes+failed,'numerator_popcount_limit':a.max_popcount,
         'signed_digits':a.signed_digits,'feasible_cells_verified_all_words':passes,
         'feasible_words_verified':allwords,'all_signed_dyadic_exclusions_verified':failed,
         'obstruction_witnesses_verified':checked,'sparse_curvature_screen':sparse,
         'source_hashes':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (a.data,a.witness,a.summary)}}
    a.output.write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
