"""Independent replay: integer positive series, exact adjacent-word boundaries, sorted pair windows."""
from datetime import datetime
from fractions import Fraction as F
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from math import factorial, isclose, prod
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
U = 1<<192
S = 1<<31
N = 1024
M = 1<<24
Q = 1<<96


def sha(b):
    return sha256(b).hexdigest()


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def exp_pos(num,den):
    assert 0 < num <= 16*den and 2*U < factorial(57)
    # t_i rounded down by <2 ticks by induction; Q192 upper tail after
    # degree 56 at x/16 <= 1 is less than one tick.
    t = a = U
    for i in range(1,57):
        t = t*num//(den*16*i)
        a += t
    b = a+113
    for _ in range(4):
        a,b = a*a//U, -(-b*b//U)
    return a,b


def inv_interval(p,q):
    return U*U//q,-(-U*U//p)


def value(word):
    assert 0 < word < 0x7f800000 and word>>23
    return ((word%8388608)+8388608) << (192+(word>>23)-150)


@lru_cache(None)
def exponential(w):
    return exp_pos(value(w),U)


def projected(f,w):
    a,b = exponential(w&(S-1))
    if f=="exp":
        return inv_interval(a,b) if w>=S else (a,b)
    if f=="sigmoid":
        y,z = inv_interval(U+a,U+b)
        return (y,z) if w>=S else (U-z,U-y)
    assert f=="tanh"
    return U*(a*a-U*U)//(a*a+U*U), -(-U*(b*b-U*U)//(b*b+U*U))


def check_rne(f,w,y):
    assert y>>31 == ((w>>31) if f=="tanh" else 0)
    r = y & (S-1)
    a,b = projected(f,w)
    assert value(r-1)+value(r) < 2*a <= 2*b < value(r+1)+value(r)


def saturation(total):
    z = [total//N + (i<total%N) for i in range(N)]
    return (sum(a*a for a in z)-total)//2


def geometry(obj):
    grouped = (0,0)
    segments = crossings = 0
    for row in obj["rows"]:
        f,w = row["function"],int(row["base"],16)
        assert w%(N*N)==0
        pos = 0
        total = [0,0]
        for s in row["segments"]:
            segments += 1
            assert s["m0"]==pos
            a = w+N*pos
            count = s["count"]
            pos += count
            b = w+N*pos-1
            g,h = projected(f,a),projected(f,b)
            u,v = s["binades"]
            for e,(l,r) in zip((u,v),(g,h),strict=True):
                assert U*(F(2)**e) < l <= r < U*(F(2)**(e+1))
            if u!=v:
                crossings += 1
                assert count==1 and s["hits_any"]==s["hits_fixed"]==N
            else:
                def curve(y):
                    if f=="exp":
                        return y
                    if f=="sigmoid":
                        return y*(1-y)*abs(1-2*y)
                    return 2*y*(1-y*y)
                dx = F(value((a&(S-1))+1)-value(a&(S-1)), U)
                k = s["curvature_down_q96"]
                assert k>0 and k <= min(curve(F(y,U)) for y in g+h)*dx**2 * F(2)**(23-u)*Q
                pairs = [0,0]
                span = [1,1]
                for d in range(1,count):
                    def limit(gap):
                        return -(-(3*Q)//(k*gap))
                    c = (min(d,limit(N*d+N-d))+min(N-d,limit(N*d-d)),
                         min(N,limit(N*d)+limit(N*d-N+1)))
                    for i in (0,1):
                        pairs[i] += (count-d)*c[i]
                        if c[i]==N:
                            span[i] = d+1
                for i,tag in enumerate(("fixed","any")):
                    p,n = s["pairs_"+tag],s["hits_"+tag]
                    assert pairs[i]==p and saturation(n)<=p
                    assert n==count*N or saturation(n+1)>p
                    assert s["banks_for_all_"+tag]==-(-count//span[i])
            total[0]+=s["hits_fixed"]
            total[1]+=s["hits_any"]
        assert pos==N and total==[row["hits_fixed"],row["hits_any"]]
        grouped = tuple(a+N*N-b for a,b in zip(grouped,total,strict=True))
    return {"segments":segments,"crossings":crossings,"miss_lower_bounds_fixed_any":grouped}


def reference(raw, rec):
    ys = [int.from_bytes(raw[:4],"little")]
    for x in raw[4:]:
        ys.append(ys[-1]-x)
    assert len(ys)==N*N==rec["count"]
    assert sha(struct.pack(f"<{len(ys)}I",*ys))==rec["raw_u32le_sha256"]
    lo,hi = inv_interval(*exp_pos(1,1))
    a,b = inv_interval(*exp_pos(1,1<<23))
    for y in ys:
        assert value(y-1)+value(y)<2*lo<=2*hi<value(y)+value(y+1)
        lo,hi = lo*a//U,-(-hi*b//U)
    return ys


def pair_replay(ys,n,lock):
    # Organize by j first. Within a stretch find widest running window
    # in sorted ordinary differences that fits two adjacent residue classes.
    def run(slice_):
        d = sorted(slice_)
        assert d[-1]-d[0]<M-2
        best = left = 0
        for right,v in enumerate(d):
            while d[left]+1<v:
                left += 1
            best = max(best, right-left+1)
        return best
    a = [ys[m*N:(m+1)*N] for m in range(N)]
    a = [line[-m:]+line[:-m] for m,line in enumerate(a)]
    p = lock["zero_byte_guard_lock"]
    tri = {}
    max_comm = 0
    for i in range(64):
        total = 0
        for x in range(i,N,64):
            for y in range(x+64,N,64):
                dif = [s-t for s,t in zip(a[x],a[y],strict=True)]
                common = run(dif[x:y])+run(dif[y:]+dif[:x])
                total += common
                max_comm = max(common,max_comm)
                if {x,y}.issubset({0,512,960}):
                    tri[f"{x},{y}"]=common
        group = n["groups"][i]
        assert group["pairs"]==total and saturation(group["hits"])<=total<saturation(group["hits"]+1)
    assert sum(g["hits"] for g in n["groups"])==n["hit_cap_64_disjoint_groups"]
    assert tri==p["m_pair_common_caps"] and sum(tri.values())<N
    assert max_comm==p["max_common_in_mod64_group"]<N-2*max(tri.values())
    assert N-64-max(tri.values())>512
    bad = []
    for j in range(N):
        counts = [0,0]
        for m in range(N):
            if m&256:
                continue
            x,y = m,m^256
            counts[0] += (a[x][j]%256 != a[y][j]%256)
            counts[1] += ((a[x][j]+a[j][x])%256 != (a[y][j]+a[j][y])%256)
        assert min(counts)>max(tri.values())
        bad.append(counts)
    assert sha(b"".join(struct.pack("<HH",*v) for v in bad))==p["disjoint_counts_sha256"]
    return {"pairs":64*120,"tri":tri,"max_common":max_comm,
            "conflict_minima":list(map(min,zip(*bad)))}


def increments(raw,lock):
    assert sha(raw)==lock["raw_sha256"]
    it = iter(struct.iter_unpack("<II",raw))
    active = 0
    by_f = {}
    for row in lock["rows"]:
        f,w = row["function"],int(row["base"],16)
        ys = {}
        for j in (0,1,256,257,512,513,768,769):
            for m in range(0,1024,64):
                l = (j-m)%1024
                if l<768:
                    x,y = next(it)
                    start = w+m*1024+l
                    check_rne(f,start,x)
                    check_rne(f,start+256,y)
                    ys[m,j] = [f"{v:08x}" for v in (start,x,y)]
        for parity,z in enumerate(row["witness"]):
            if z is None:
                continue
            assert z[0][1]==z[1][1] and z[0][1]%2==parity
            dif = set()
            for m,j,*data in z:
                assert m%2==0 and ys[m,j]==data
                dif.add((int(data[1],16)-int(data[2],16))%M)
            assert len(dif)==2
        assert bool(all(row["witness"]))==row["must_reject_all_words"]
        active+=int(all(row["witness"]))
        k=f+("-" if w>=S else "+")
        by_f[k]=by_f.get(k,0)+int(all(row["witness"]))
    assert next(it,None) is None and by_f==lock["vetoed_rows_of_72"]
    return {"calls":len(raw)//4,"closed_rows":active,"vetoes":by_f}


def ratios(obj):
    ct = 0
    for key,details in obj["details"].items():
        r = prod((g["model"]/g["old"])**p for groups in details.values()
                 for g,p in zip(groups,(.55,.3,.05),strict=True))**(1/6)
        for name,size in obj["size_scenarios"].items():
            factor=prod((65536+size[t])/(65536+v) for t,v in obj["old_bytes"].items())**.25
            assert isclose(r*factor,obj["summary"][key][name],rel_tol=1e-12)
            ct+=1
    return ct


def replay():
    obj = {"started":stamp(),"script_sha256":sha(Path(__file__).read_bytes())}
    src = {f.name:f.read_bytes() for f in HERE.iterdir()
           if f.name in {"screen.json","natural.json","lock.json","budget.json",
                         "increments.u32le.gz","exp-deltas.u8.gz"}}
    obj["inputs_sha256"] = {k:sha(v) for k,v in sorted(src.items())}
    screen,nat,lock,budget = [json.loads(src[n+".json"]) for n in ("screen","natural","lock","budget")]
    for n,r in zip(("screen","natural","lock","budget"), (screen,nat,lock,budget),strict=True):
        assert sha((HERE/(n+".py")).read_bytes())==r["script_sha256"]
    obj["geometry"] = geometry(screen)
    ys = reference(gzip.decompress(src["exp-deltas.u8.gz"]),nat)
    obj["exp_rne_words"]=len(ys)
    obj["pair_proof"]=pair_replay(ys,nat,lock)
    obj["increments"]=increments(gzip.decompress(src["increments.u32le.gz"]),lock)
    obj["group_ratios_reconstructed"]=ratios(budget)
    obj["finished"]=stamp()
    return obj


if __name__=="__main__":
    out = replay()
    print(out)
    (HERE/"audit.json").write_bytes((json.dumps(out,indent=2)+"\n").encode())
