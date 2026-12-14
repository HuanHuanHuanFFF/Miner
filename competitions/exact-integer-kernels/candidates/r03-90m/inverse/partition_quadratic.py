"""Adaptive exact-strip quadratic partition and coefficient precision probe.

Each accepted mathematical polynomial is checked with exact integers. The
integer evaluator is an additional experiment and may fail (recorded below).
"""
import argparse
import hashlib
import json
from pathlib import Path
import time
import numpy as np
from discrete_quadratic import remez

def quantize_eval(ys, cert, power, q):
    # p(i)=c0+c1*i+c2*i*i, relative to ys[0]. Translate to t=i/2^power.
    nums=cert['coefficient_numerators'];den=cert['coefficient_denominator']
    co=[(nums[j]*(1<<(q+j*power))*2+den)//(2*den) for j in range(3)]
    # The base is adjusted by nearest integer, keeping c0 small if possible.
    base=int(ys[0]);t=np.arange(len(ys),dtype=np.int64)
    # Every probe product has an explicit 63-bit range check.
    maxfirst=abs(co[2])*(len(ys)-1)
    maxsecond=(abs(co[1])+(maxfirst>>power)+1)*(len(ys)-1)
    if max(co)>2**31-1 or min(co)<-2**31 or max(maxfirst,maxsecond)>2**63-1:
        return {'q':q,'status':'COEFFICIENT_OR_PRODUCT_OVERFLOW','coefficients':co}
    out=base+((co[0]+(((co[1]+((co[2]*t)>>power))*t)>>power)+(1<<(q-1)))>>q)
    bad=np.flatnonzero(out!=ys.astype(np.int64))
    return {'q':q,'status':'EXACT_ALL_WORDS' if len(bad)==0 else 'ROUNDING_MISMATCH',
            'mismatches':int(len(bad)),'first_mismatch':int(bad[0]) if len(bad) else None,
            'coefficients':co,'base_word':base,'max_first_product_abs_bound':maxfirst,
            'max_second_product_abs_bound':maxsecond}

def main():
    p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--start-word',type=lambda s:int(s,0),default=0x3f000000)
    p.add_argument('--root-power',type=int,default=17);p.add_argument('--minimum-power',type=int,default=0)
    a=p.parse_args();data=np.memmap(a.data,dtype='<u4',mode='r')
    leaves=[];obstructions=[];unresolved=[];tests=0;start=time.perf_counter()
    def visit(begin,power):
        nonlocal tests
        tests+=1;n=1<<power;ys=data[begin:begin+n];c=remez(ys)
        if c['verdict']=='FEASIBLE_CLOSED_STRIPS_EXACT':
            quant=[quantize_eval(ys,c,power,q) for q in (12,14,16,18,20)]
            leaves.append({'word_start':f'{a.start_word+begin:08x}','cell_bits':power,**c,'integer_probe':quant})
            return 0
        if power<=a.minimum_power:
            problem={'word_start':f'{a.start_word+begin:08x}','cell_bits':power,**c}
            unresolved.append(problem)
            if c['verdict']=='INFEASIBLE_EXACT':obstructions.append(problem)
            return int(c['verdict']=='INFEASIBLE_EXACT')
        count=visit(begin,power-1)+visit(begin+(n>>1),power-1)
        if count==0 and c['verdict']=='INFEASIBLE_EXACT':
            obstructions.append({'word_start':f'{a.start_word+begin:08x}','cell_bits':power,**c});return 1
        return count
    lower=0
    for begin in range(0,len(data),1<<a.root_power):lower+=visit(begin,a.root_power)
    out={'data_file':str(a.data),'data_sha256':hashlib.sha256(a.data.read_bytes()).hexdigest(),
         'words':len(data),'covered_words':sum(1<<x['cell_bits'] for x in leaves),
         'mathematical_leaves':len(leaves),'disjoint_infeasible_intervals':lower,
         'arbitrary_partition_piece_lower_bound':lower+1 if lower else 1,
         'leaves_by_bits':{str(p):sum(z['cell_bits']==p for z in leaves) for p in sorted({z['cell_bits'] for z in leaves})},
         'integer_probe_summary':{str(q):{'passing_cells':sum(next(v for v in z['integer_probe'] if v['q']==q)['status']=='EXACT_ALL_WORDS' for z in leaves),
                                         'mismatch_cells':sum(next(v for v in z['integer_probe'] if v['q']==q)['status']=='ROUNDING_MISMATCH' for z in leaves),
                                         'overflow_cells':sum(next(v for v in z['integer_probe'] if v['q']==q)['status']=='COEFFICIENT_OR_PRODUCT_OVERFLOW' for z in leaves)} for q in (12,14,16,18,20)},
         'remez_tests':tests,'wall_seconds':time.perf_counter()-start,'leaves':leaves,
         'disjoint_obstruction_certificates':obstructions,'unresolved':unresolved,
         'limits':['partition is dyadic, not an optimal arbitrary-boundary partition',
                   'lower bound uses disjoint exact infeasibility certificates, allowing free real coefficients',
                   'coefficient quantization uses one fixed minimax solution per cell; failed rounding does not prove all integer coefficients impossible',
                   'integer probe uses signed arithmetic right shifts and explicit 64-bit products; a legal C implementation needs its own audit',
                   'no target instruction measurements or complete EIK gate']}
    a.output.write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k not in ('leaves','disjoint_obstruction_certificates','unresolved')},indent=2))
if __name__=='__main__':main()
