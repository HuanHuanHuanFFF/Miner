"""Independent small-modulus falsification for two shifted affine operands."""
import hashlib,json,pathlib,random,time
R=pathlib.Path(__file__).resolve().parent
rng=random.Random(661203121);count=500000;qualified=0;nonzero=0;start=time.monotonic();failures=[]
lengths={};both_shifted=0;invariant_failures=[]
for trial in range(count):
    bits=rng.randrange(3,15);M=1<<bits;s1=rng.randrange(bits);s2=rng.randrange(bits)
    ell=rng.randrange(max(s1,s2),bits+2);L=1<<ell;K=M//(1<<max(s1,s2))
    def slope():
        if rng.randrange(12)==0:return 0
        return (-1 if rng.randrange(2) else 1)*(1<<rng.randrange(bits+2))
    a,c=slope(),slope();b,d,C=[rng.randrange(-M,M) for _ in range(3)];r=rng.randrange(L)
    length=rng.randrange(3,17)
    values=[(((((a*(r+L*j)+b)%M)>>s1)*(((c*(r+L*j)+d)%M)>>s2))+C)%M for j in range(length)]
    second=[values[j+2]-2*values[j+1]+values[j] for j in range(length-2)]
    target=(2*(a*L//(1<<s1))*(c*L//(1<<s2)))%K
    if any(v%K!=target for v in second):
        invariant_failures.append({'trial':trial,'M':M,'L':L,'s1':s1,'s2':s2,'second':second,'target':target})
    B=max(abs(v) for v in second)
    if 2*B>=K:continue
    qualified+=1;lengths[length]=lengths.get(length,0)+1
    both_shifted+=int(s1>0 and s2>0)
    if second[0]:nonzero+=1
    curvature=abs(second[0])//2
    if len(set(second))!=1 or second[0]%2 or (curvature and curvature&(curvature-1)):
        failures.append({'M':M,'L':L,'s1':s1,'s2':s2,'a':a,'b':b,'c':c,'d':d,'C':C,'r':r,'values':values,'second':second})
out={'status':'NO_COUNTEREXAMPLE_FOUND' if not failures and not invariant_failures else 'COUNTEREXAMPLE_FOUND',
     'seed':661203121,'trials':count,'premise_satisfying_trials':qualified,'nonzero_curvature_trials':nonzero,
     'both_operands_shifted_qualified':both_shifted,'qualified_by_length':lengths,
     'invariant_failures':invariant_failures,'failures':failures,'seconds':time.monotonic()-start,
     'script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
     'limitations':['small-modulus randomized falsification only','the theorem remains the explicit restricted mathematical argument','no inverse target-cell data were rerun']}
(R/'reduced-modulus-check.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
