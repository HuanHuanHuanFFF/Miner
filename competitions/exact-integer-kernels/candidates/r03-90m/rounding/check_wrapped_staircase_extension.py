"""Small-modulus falsification of the separately stated restricted extension."""
import hashlib,json,pathlib,random,time
R=pathlib.Path(__file__).resolve().parent
rng=random.Random(661203119);count=100000;qualified=0;nonconstant=0;start=time.monotonic();failures=[]
for trial in range(count):
    bits=rng.randrange(6,13);M=1<<bits
    period_bits=rng.randrange(1,min(4,bits-2)+1);L=1<<period_bits
    s=rng.randrange(period_bits+1)
    def slope():
        if rng.randrange(12)==0:return 0
        return (-1 if rng.randrange(2) else 1)*(1<<rng.randrange(bits))
    a,c=slope(),slope();b,d,C=[rng.randrange(M) for _ in range(3)];r=rng.randrange(L)
    values=[((a*(r+L*j)+b)*(((c*(r+L*j)+d)%M)>>s)+C)%M for j in range(8)]
    second=[values[j+2]-2*values[j+1]+values[j] for j in range(6)]
    B=max(abs(v) for v in second)
    if 2*B>=M//L:continue
    qualified+=1
    if second[0]:nonconstant+=1
    curvature=abs(second[0])//2
    if len(set(second))!=1 or second[0]%2 or (curvature and curvature&(curvature-1)):
        failures.append({'M':M,'L':L,'s':s,'a':a,'b':b,'c':c,'d':d,'C':C,'r':r,'values':values,'second':second})
out={'status':'NO_COUNTEREXAMPLE_FOUND' if not failures else 'COUNTEREXAMPLE_FOUND',
     'seed':661203119,'trials':count,'premise_satisfying_trials':qualified,'nonzero_curvature_trials':nonconstant,
     'failures':failures,'seconds':time.monotonic()-start,
     'script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
     'limitations':['small-modulus randomized falsification only','the theorem remains the explicit restricted mathematical argument','no target-cell data were rerun']}
(R/'wrapped-staircase-check.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
