"""Combine existing residue and affine-block counts for a unit-slope staircase."""
import csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent;RT=ROOT.parents[4]/'.runtime/eik-r03-inverse';records=[]
for name in ('sigmoid','tanh'):
    p=ROOT/f'{name}-packed512-audit.json';q=RT/f'{name}-cell-affine.csv'
    residue=json.loads(p.read_text());affine=list(csv.DictReader(q.open()))
    low={r['original_cell'] for r in residue['records'] if r['excluded_wrapped_staircase']}
    high={i for i,r in enumerate(affine) if int(r['minimum_affine_pieces'])>17}
    both=sorted(low&high)
    records.append({'function':name,'excluded_all_inner_shifts':len(both),'cell_indices':both,
                    'small_shift_exclusions':len(low),'large_shift_exclusions':len(high),
                    'hashes':{str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in (p,q)}})
out={'scope':'one unshifted affine first operand with zero/signed-power-of-two slope; one wrapped and logically shifted affine second operand with slope +/-1; constant final offset and final quotient; all inner shifts0..31',
     'proof':'shifts0..9 obey the period512 residue obstruction; shifts>=10 have at most16384/1024+1=17 constant staircase blocks, each rounded affine by the modular affine lifting lemma',
     'limits':['restricted family only','the affine-piece count uses the previously checked exact hull implementation; this is a composition of existing receipts, not a new target measurement'],
     'records':records}
(ROOT/'combined-period-bound.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({'scope':out['scope'],'excluded_all_inner_shifts':{r['function']:r['excluded_all_inner_shifts'] for r in records}}))
