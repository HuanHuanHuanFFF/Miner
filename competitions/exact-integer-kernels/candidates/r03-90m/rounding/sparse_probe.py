"""Feasibility probe of generic full-domain sparse rounding correction.

Not a candidate, a proof, or a scorer input generator. Binary64 is only a
discovery oracle; recorded disagreements must be independently confirmed.
Every word in each stated interval is scanned, with no test-set selection.
"""
import argparse, hashlib, json, math, pathlib, time
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent

def words(x):
    return np.asarray(x, dtype=np.float32).view(np.uint32)

def evaluate(name, x):
    if name == 'sigmoid+': return 1 / (1 + np.exp(-x))
    if name == 'sigmoid-': return 1 / (1 + np.exp(x))
    if name == 'tanh': return np.tanh(x)
    if name == 'exp+': return np.exp(x)
    if name == 'exp-': return np.exp(-x)
    raise ValueError(name)

def scan(name, bitstride, degree, lo, hi, guards):
    start, stop = int(words(lo)), int(words(hi))
    stride = 1 << bitstride
    ws = np.arange(start, stop, stride, dtype=np.uint32)
    left, right = ws.view(np.float32).astype(float), (ws+stride).view(np.float32).astype(float)
    center, radius = (left+right)/2, (right-left)/2
    nodes = np.cos((np.arange(degree+1)+.5)*math.pi/(degree+1))
    vals = evaluate(name, center[:,None]+radius[:,None]*nodes)
    inv = np.linalg.inv(np.vander(nodes, degree+1, increasing=True))
    coefs = vals @ inv.T
    exponents = np.frexp(evaluate(name, center))[1] - 1
    ulps = np.ldexp(np.ones(len(ws)), exponents-23)
    c = coefs / ulps[:,None]
    models = {'ideal': c}
    for guard in guards:
        models['q'+str(guard)] = np.rint(c * 2.**guard) / 2.**guard
    stats = {k:{'disagreements':0, 'max_abs_ulp_error':0., 'first_disagreements':[],
                'cells_with_disagreements':set(), 'error_direction':{'down':0,'up':0}}
             for k in models}
    begin = time.monotonic()
    for first in range(start, stop, 1<<19):
        w = np.arange(first, min(first+(1<<19),stop), dtype=np.uint32)
        x = w.view(np.float32).astype(float)
        i = ((w-start)>>bitstride).astype(np.int64)
        t = ((w & (stride-1)).astype(float)-(stride/2))/(stride/2)
        exact = evaluate(name,x)
        ref = words(exact)
        for k, coeff in models.items():
            p = coeff[i,degree]
            for d in range(degree-1,-1,-1): p = p*t+coeff[i,d]
            pred = words(p*ulps[i])
            bad = np.flatnonzero(pred != ref)
            s = stats[k]
            s['disagreements'] += len(bad)
            s['max_abs_ulp_error'] = max(s['max_abs_ulp_error'],float(np.max(np.abs(p-exact/ulps[i]))))
            if len(bad):
                s['cells_with_disagreements'].update(i[bad].tolist())
                s['error_direction']['down'] += int(np.count_nonzero(pred[bad]<ref[bad]))
                s['error_direction']['up'] += int(np.count_nonzero(pred[bad]>ref[bad]))
                for j in bad[:max(0,32-len(s['first_disagreements']))]:
                    s['first_disagreements'].append({'input_word':hex(int(w[j])), 'expected_word':hex(int(ref[j])), 'predicted_word':hex(int(pred[j]))})
    for s in stats.values():
        s['cells_with_disagreements'] = len(s['cells_with_disagreements'])
        s['correction_bytes_4_per_exception'] = 4*s['disagreements']
        s['correction_bytes_2_per_exception_if_cell_le_65536'] = 2*s['disagreements'] if bitstride<=16 else None
    return {'function':name,'lo':lo,'hi_exclusive':hi,'bitstride':bitstride,'degree':degree,
            'inputs':stop-start,'rows':len(ws),'coefficient_bytes_at_4_per_coeff':len(ws)*(degree+1)*4,
            'seconds':time.monotonic()-begin,'models':stats}

if __name__ == '__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--functions',nargs='+',default=['sigmoid+','sigmoid-','tanh'])
    ap.add_argument('--bitstrides',nargs='+',type=int,default=[16,17])
    ap.add_argument('--degree',type=int,default=3)
    ap.add_argument('--guards',nargs='+',type=int,default=[8,12,16])
    ap.add_argument('--out',default='sparse-results.json')
    a=ap.parse_args()
    out={'kind':'exhaustive contiguous-domain numerical feasibility, not full-function proof',
         'source_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
         'limitations':['binary64 discovery oracle, not official exact-c',
                        'coefficient quantization modeled but integer evaluation is not',
                        'no official benchmark or all-input correctness claim'], 'results':[]}
    for name in a.functions:
        for p in a.bitstrides:
            row=scan(name,p,a.degree,.125,8. if name=='tanh' else 16.,a.guards)
            out['results'].append(row)
            (ROOT/a.out).write_text(json.dumps(out,indent=2),encoding='utf-8')
            print(json.dumps({k:v for k,v in row.items() if k!='models'}),flush=True)
            print({k:(s['disagreements'],s['max_abs_ulp_error']) for k,s in row['models'].items()},flush=True)
