"""Independently confirm discovery disagreements at 90 decimal digits."""
import hashlib,json,pathlib,struct
import mpmath as mp
R=pathlib.Path(__file__).resolve().parent
mp.mp.dps=90
def value(w): return mp.mpf(struct.unpack('<f',struct.pack('<I',w))[0])
def round32(x):
    # Binary64 gives a neighboring float32; choose by exact MP distance.
    v=struct.unpack('<I',struct.pack('<f',float(x)))[0]
    return min(range(max(0,v-2),v+3),key=lambda w:(abs(value(w)-x),w&1))
def function(name,x):
    if name=='tanh':return mp.tanh(x)
    if name=='sigmoid+':return 1/(1+mp.exp(-x))
    if name=='sigmoid-':return 1/(1+mp.exp(x))
    if name=='exp+':return mp.exp(x)
    if name=='exp-':return mp.exp(-x)
    raise ValueError(name)
data=json.loads((R/'sparse-results.json').read_text())
checks=[]
for row in data['results']:
    for model,stat in row['models'].items():
        for sample in stat['first_disagreements']:
            w=int(sample['input_word'],16)
            actual=round32(function(row['function'],value(w)))
            checks.append({'function':row['function'],'bitstride':row['bitstride'],'model':model,
                           **sample,'mp_word':hex(actual),'discovery_oracle_correct':actual==int(sample['expected_word'],16)})
out={'precision_decimal_digits':90,'checks':len(checks),'all_discovery_oracles_confirmed':all(c['discovery_oracle_correct'] for c in checks),
     'source_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(), 'records':checks}
(R/'mp-confirmation.json').write_text(json.dumps(out,indent=2))
print({k:v for k,v in out.items() if k!='records'})
