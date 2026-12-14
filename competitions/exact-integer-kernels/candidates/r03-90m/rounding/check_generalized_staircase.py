"""Falsify the generalized staircase lemma on independent small-modulus samples."""
import hashlib,json,pathlib,random,time
R=pathlib.Path(__file__).resolve().parent
rng=random.Random(661203120);count=200000;qualified=0;nonzero=0;start=time.monotonic();failures=[]
lengths={};weak_only=0
for trial in range(count):
    bits=rng.randrange(4,14);M=1<<bits;s=rng.randrange(bits)
    ell=rng.randrange(s,bits+2);L=1<<ell
    def slope():
        if rng.randrange(12)==0:return 0
        return (-1 if rng.randrange(2) else 1)*(1<<rng.randrange(bits+2))
    a,c=slope(),slope();b,d,C=[rng.randrange(-M,M) for _ in range(3)];r=rng.randrange(L)
    length=rng.randrange(5,17)
    values=[((a*(r+L*j)+b)*(((c*(r+L*j)+d)%M)>>s)+C)%M for j in range(length)]
    second=[values[j+2]-2*values[j+1]+values[j] for j in range(length-2)]
    B=max(abs(v) for v in second)
    if 2*B>=M//(1<<s):continue
    qualified+=1;lengths[length]=lengths.get(length,0)+1
    weak_only+=int(2*B*L>=M)
    if second[0]:nonzero+=1
    curvature=abs(second[0])//2
    if len(set(second))!=1 or second[0]%2 or (curvature and curvature&(curvature-1)):
        failures.append({'M':M,'L':L,'s':s,'a':a,'b':b,'c':c,'d':d,'C':C,'r':r,'values':values,'second':second})
out={'status':'NO_COUNTEREXAMPLE_FOUND' if not failures else 'COUNTEREXAMPLE_FOUND',
     'seed':661203120,'trials':count,'premise_satisfying_trials':qualified,'nonzero_curvature_trials':nonzero,
     'generalized_only_premise_trials':weak_only,'qualified_by_length':lengths,
     'failures':failures,'seconds':time.monotonic()-start,
     'script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
     'limitations':['small-modulus randomized falsification only','the theorem remains the explicit restricted mathematical argument','no inverse target-cell data were rerun']}
(R/'generalized-staircase-check.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
