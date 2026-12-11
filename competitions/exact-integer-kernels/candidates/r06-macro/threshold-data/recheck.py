"""Independent interval and counting checks; read generated evidence only."""
from collections import defaultdict
import gzip
from hashlib import sha256
import importlib.util
import json
from fractions import Fraction as F
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("integer_check",HERE.parent/"dispatch-code/audit.py")
integer=importlib.util.module_from_spec(spec)
spec.loader.exec_module(integer)
D=1<<40
N=2048


def read(name,digest):
    data=(HERE/(name+".jsonl.gz")).read_bytes()
    assert sha256(data).hexdigest()==digest
    return [json.loads(s) for s in gzip.decompress(data).splitlines()]


def check_pair(i,j,slopes,e):
    a,b=slopes[i],slopes[j]
    if not a or not b:
        return N
    lower=max(0,a[0]-b[1],b[0]-a[1])
    if a[2]==b[2]:
        delta=abs(i-j)<<16
        scale=2**(23-e)*D
        v=min(a[0],b[0])*min(a[3],b[3])*delta
        lower=max(lower,v//scale)
    if not lower:
        return N
    length=min(N,1+(3*D//32)//lower)
    if length<N:
        assert length*lower*32>3*D
    return length


def main():
    cap=json.loads((HERE/"cap.json").read_bytes())
    natural=read("natural",cap["natural_sha256"])
    bands={(f,w):bands for f,w,bands in read("slope",cap["slope_sha256"])}
    for f,w,x,y in natural:
        integer.certify(f,w,x)
        integer.certify(f,w+65535,y)
        q=bands[f,w&0xff800000][(w>>16)&127]
        if not q:
            continue
        low,high,b,factor=q
        e=((w>>23)&255)-127
        assert high*2*65536+3*D < D<<26
        for r in (x,y):
            assert ((r>>23)&255)==b+127 and r%8388608
            exact=F(integer.dyadic(r&0x7fffffff),1<<149)
            for t in (exact-F(2)**(b-24),exact+F(2)**(b-24)):
                if f=="exp":
                    deriv,fac=t,1
                elif f=="sigmoid":
                    assert not factor or (t>F(1,2))==(w<1<<31)
                    deriv,fac=t-t*t,abs(1-2*t)
                else:
                    deriv,fac=1-t*t,2*t
                assert low<=deriv*F(2)**(e-b)*D<=high and factor<=D*fac
    groups=read("clusters",cap["clusters_sha256"])
    counts=defaultdict(int); cover=set()
    for f,w,r,j,ids,limit,cross in groups:
        band=bands[f,w]
        e=((w>>23)&255)-127
        lower,upper,bits={"exp":(102,134,16),"sigmoid":(103,134,16),"tanh":(115,131,14)}[f]
        for x in ids:
            prefix=((w>>16)&32767)+x
            dist=(prefix+r-lower*128)*(upper*128+30-r-prefix)
            assert dist>=0 and ((w>>31)*64+(dist>>bits)%64)==j
            key=(f,w,r,x)
            assert key not in cover
            cover.add(key)
        actual=sum(check_pair(u,v,band,e) for u in ids for v in ids if v>u)
        assert cross==actual
        assert limit*(limit-N)<=2*cross*N<(limit+1)*(limit+1-N)
        counts[f]+=limit
    assert len(cover)==54*32*128 and dict(counts)==cap["hits_caps"]
    arbitrary=0
    for (f,w),band in bands.items():
        e=((w>>23)&255)-127
        value,n,cross=cap["free_address"][1][f+"/"+f"{w:08x}"]
        valid=[i for i,x in enumerate(band) if x]
        assert n==len(valid)
        assert sum(check_pair(i,j,band,e) for i in valid for j in valid if j>i)==cross
        v=value//32-(128-n)*N
        m=64*N
        assert v==min(v,n*N,m+cross) and v*(v-m)<=2*cross*m
        assert v>=min(n*N,m+cross) or (v+1)*(v+1-m)>2*cross*m
        arbitrary+=value
    assert (54<<23)-arbitrary==cap["free_address"][0]
    result={"independent_rank_method":"Q256 interval and exact adjacent midpoints",
            "n_endpoints":len(natural)*2,"clusters":len(groups),"covers":len(cover),
            "fixed_required_declines":(54<<23)-sum(counts.values()),
            "any64_required_declines":(54<<23)-arbitrary,
            "integer_checker_sha256":sha256(Path(spec.origin).read_bytes()).hexdigest()}
    print(result)
    (HERE/"recheck.json").write_bytes((json.dumps(result,indent=2)+"\n").encode("ascii"))


if __name__=="__main__":
    main()
