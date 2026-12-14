"""Read-only mathematical/source-binding review of the neighboring exp kernel."""
from fractions import Fraction
import hashlib,json,pathlib,re,struct
R=pathlib.Path(__file__).resolve().parent;ROOT=R.parents[4]
E=R.parent/'exp-reformulation';T=ROOT/'.runtime/eik-r03-exp'
source_path=T/'integer-canonical-lookup.c';raw=source_path.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='5bb3d0dc8fc6ad2b91b90fe436ddbe02b50dca446af85afee889527ddeb3a15f'
text=raw.decode()
constant=int(re.search(r'#define EIK_R03_INV_LN2_Q39\s+(\d+)ull',text).group(1))
# A separately recomputed 64-term enclosure is already ample for this rounding.
n=64
lnlo=sum((Fraction(2,(2*k+1)*3**(2*k+1)) for k in range(n)),Fraction())
lnhi=lnlo+Fraction(2,(2*n+1)*3**(2*n+1))*Fraction(9,8)
low,high=Fraction(1<<39)/lnhi,Fraction(1<<39)/lnlo
nearest=lambda f:(2*f.numerator+f.denominator)//(2*f.denominator)
assert nearest(low)==nearest(high)==constant
m_max=(1<<24)-1
range_product=m_max*constant+(1<<29)
cm_max=((1<<32)-1)**2+(1<<31)
assert range_product<1<<64 and cm_max<1<<64
coeff=[8133612,38438198,239918321,1031401256,2977075864]
assert sum(coeff)==(1<<32)-45
table_match=re.search(r'eik_r03_canonical_table\s*\[[^\]]*\]\s*=\s*\{(.*?)\};',text,re.S)
assert table_match
tokens=re.findall(r'0x[0-9a-fA-F]+u?|\d+u?',table_match.group(1))
table=[int(s.rstrip('u'),0) for s in tokens]
assert len(table)==4096
decoded=struct.pack('<4096I',*table)
table_raw=(E/'integer-value-table-h10-p6.bin').read_bytes()
assert decoded==table_raw
prepared=(T/'integer-value-tables.c').read_text()
assert 'double t=' not in prepared and 'float x;' not in prepared
assert 'uint32_t e=i>>23,m=(w&0x7fffffu)|0x800000u;' in prepared
assert '(int32_t)(y-(bias<<23)) - pred' in prepared
assert 'N=0x01000000u' in prepared
out={'status':'PASS_NO_CORRECTNESS_DEFECT_FOUND_IN_REVIEWED_ITEMS',
     'reviewed_source_sha256':hashlib.sha256(raw).hexdigest(),
     'independent_ln2_enclosure_terms':n,'inverse_ln2_q39':constant,
     'constant_error_q32_bound_for_abs_x_lt4':'strictly less than 1/64; total reduction error including integer rounding <=33/64',
     'max_range_product_plus_rounding':range_product,'range_product_u64_headroom':(1<<64)-1-range_product,
     'universal_u32_product_plus_rounding_max':cm_max,'cm_u64_headroom':(1<<64)-1-cm_max,
     'positive_coefficient_sum':sum(coeff),'positive_sum_below_u32_limit':45,
     'prediction_identity':'uint32(((uint64)a-181)>>9) == floor((a-181)/512) mod 2^32; underflow adds 2^55 after shift, which vanishes modulo 2^32',
     'source_table_matches_census_bytes':True,'table_sha256':hashlib.sha256(table_raw).hexdigest(),
     'table_keys':65536,'table_words':4096,'table_bytes':len(table_raw),
     'prepared_census_sha256':hashlib.sha256((T/'integer-value-tables.c').read_bytes()).hexdigest(),
     'review_script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
     'restrictions':['valid dispatch domain is exactly -4<x<=-1; sentinel zero is safe only because exp outputs there are positive nonzero normal values',
                     'range reduction is bounded approximation, not a proof that magnitude equals correctly rounded true x/log(2) in Q32',
                     'table correctness is a complete finite census relative to the pinned public parent; not independent all-input exact-c correctness or an official gate',
                     'code 0 means defer for conflicting or unvisited keys; outside-correction-range cases would also defer, although the recorded census reports zero such cases'],
     'cost_review':'one Q39 range product plus five wide rounded polynomial products remains; no speed conclusion is inferred'}
(R/'exp-canonical-review.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
