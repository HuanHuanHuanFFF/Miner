"""Pairwise simultaneous-acceptance bound on arbitrary additive tail tables."""
from collections import defaultdict
from fractions import Fraction as F
from math import isqrt
import json
from core import FN,HERE,P,R,SIGN,project,dump,packed,unpacked

D=1<<40
LENGTH=R//P
U=1<<23


def slope(f,w,y,z):
    # Leave every cell with a power-of-two boundary entirely unconstrained.
    y,z=sorted((y&(SIGN-1),z&(SIGN-1)))
    if y>>23!=z>>23 or min(y%U,z%U)==0:
        return None
    b=(y>>23)-127
    e=((w>>23)&255)-127
    a=(2*(U+y%U)-1)*F(2)**(b-24)
    h=(2*(U+z%U)+1)*F(2)**(b-24)
    if f=="exp":
        l,r=a,h
    elif f=="sigmoid":
        l,r=sorted((a*(1-a),h*(1-h)))
        if a<=F(1,2)<=h:
            r=F(1,4)
    else:
        l,r=1-h*h,1-a*a
    unit=D*F(2)**(e-b)
    low,high=l*unit,r*unit
    lo=low.numerator//low.denominator
    hi=-((-high.numerator)//high.denominator)
    assert 0<lo<=hi and 2*hi*R+3*D < D*(1<<26)
    # On one output binade, |F''| = |F'| * 2^(e-23) * factor.
    # The factor is monotone on either side of zero (sign stays fixed).
    factor={"exp":1,"sigmoid":max(0,1-2*h,2*a-1),"tanh":2*a}[f]
    return lo,hi,b,int(factor*D)


def simultaneous(x,y,e,gap):
    if x is None or y is None:
        return LENGTH
    d=max(x[0]-y[1],y[0]-x[1])
    if x[2]==y[2]:
        # All intermediate magnitudes have that same exponent by monotonicity.
        lower=min(x[0],y[0])*min(x[3],y[3])*gap*R//(D<<(23-e))
        d=max(d,lower)
    if d<=0:
        return LENGTH
    # Allowed differences of true continuous ranks fit a window of width 3.
    return min(LENGTH,1+3*D//(P*d))


def capacity(group,pair):
    cross=sum(pair[i][j] for k,i in enumerate(group) for j in group[:k])
    # T^2/L - T <= 2 sum_{i<j} |S_i intersect S_j|
    cap=(LENGTH+isqrt(LENGTH**2+8*LENGTH*cross))//2
    assert LENGTH<=cap<=len(group)*LENGTH
    return cap,cross


def main():
    natural=json.loads((HERE/"host.json").read_bytes())["natural_sha256"]
    limits={(f,w):slope(f,w,y,z) for f,w,y,z in unpacked("natural.jsonl.gz",natural)}
    assert len(limits)==6912
    output=[]
    slopes=[]
    stats={}; flexible={}
    example=None
    for f in FN:
        for sg in (0,SIGN):
            for e in range(-5,4):
                w0=sg+((e+127)<<23)
                band=[limits[f,w0+x*R] for x in range(128)]
                slopes.append([f,w0,band])
                pair=[[simultaneous(x,y,e,abs(j-i)) for j,y in enumerate(band)] for i,x in enumerate(band)]
                valid=[i for i,p in enumerate(band) if p is not None]
                cross=sum(pair[i][j] for k,i in enumerate(valid) for j in valid[:k])
                # Any assignment to <=64 curves per sign, exponent and rho.
                # Sum over all classes; allow all invalid cells through.
                simple=64*LENGTH+cross
                m=64*LENGTH
                quadratic=(m+isqrt(m*m+8*m*cross))//2
                per_rho=min(len(valid)*LENGTH,simple,quadratic)+(128-len(valid))*LENGTH
                flexible[f+"/"+f"{w0:08x}"]=[per_rho*P,len(valid),cross]
                maxhits=0
                for rho in range(P):
                    clusters=defaultdict(list)
                    for i in range(128):
                        _,q,j=project(f,w0+i*R+rho)
                        assert q>=0
                        clusters[j].append(i)
                    for j,ids in sorted(clusters.items()):
                        cap,cross=capacity(ids,pair)
                        maxhits+=cap
                        output.append([f,w0,rho,j,ids,cap,cross])
                        if f=="exp" and w0==0x3f800000 and rho==0 and example is None and len(ids)>10:
                            a,b=ids[0],ids[-1]
                            example={"row":output[-1],"prefixes":[a,b],"slope_intervals":[band[a],band[b]],
                                     "pair_cap":pair[a][b]}
                stats[f+"/"+f"{w0:08x}"]=maxhits
    totals={f:sum(c for key,c in stats.items() if key.startswith(f+"/")) for f in FN}
    report={"scope":"Central e=-5..3, all signed words; simultaneous capacity, not observed coverage.",
            "natural_sha256":natural,"slope_denominator":D,"unguarded_seams":sum(x is None for x in limits.values()),
            "columns":["f","signed_base","rho","j","high_prefixes","hit_cap","pair_cap_sum"],
            "slope_sha256":packed("slope.jsonl.gz",slopes),"clusters_sha256":packed("clusters.jsonl.gz",output),
            "n_clusters":len(output),"per_band_caps":stats,"example":example,"hits_caps":totals,
            "free_address":[sum(1<<23 for _ in flexible)-sum(x[0] for x in flexible.values()),flexible],
            "input_pairs":54*U,"mandatory_misses":54*U-sum(totals.values())}
    print(report["n_clusters"],totals,report["mandatory_misses"],report["example"])
    dump("cap.json",report)


if __name__=="__main__":
    main()
