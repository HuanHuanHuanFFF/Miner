"""Independent rational replay: exact RNE enclosures, signs, and mixed witnesses."""
from datetime import datetime
from fractions import Fraction as F
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import prod
from pathlib import Path
from struct import iter_unpack
from time import perf_counter

HERE = Path(__file__).resolve().parent
ISO = ("sigmoid+","sigmoid-","tanh")
UNIT = 1 << 192
LEFT, ROWLEN = 0x3d000000, 1 << 19
GRID = [0]+[(2*i+1)*16384 for i in range(16)]+[ROWLEN-1]


def hashed(b):
    return sha256(b).hexdigest()


def val(w):
    a, k = (w%8388608)+8388608, w//8388608-150
    return F(a*2**max(k,0),2**max(-k,0))


def ceildiv(x,n):
    return (x+n-1)//n


@lru_cache(maxsize=None)
def ref(w):
    p = val(w)*UNIT/16
    assert p.denominator == 1 and 0 < p <= UNIT
    u = p.numerator
    l = h = a = b = UNIT
    for i in range(1,65):
        a = (a*u)//(UNIT*i)
        b = ceildiv(b*u,UNIT*i)
        l += a
        h += b
    h += ceildiv(2*b*u,UNIT*65)
    for _ in range(4):
        l, h = (l*l)//UNIT, ceildiv(h*h,UNIT)
    assert h>l>UNIT
    dl, dh = F(UNIT,UNIT+h), F(UNIT,UNIT+l)
    return ((1-dh,1-dl),(dl,dh),(1-2*dh,1-2*dl))


def rounding(w, y, k, exponent=None):
    lo, hi = ref(w)[k]
    prev, mid, nex = val(y-1),val(y),val(y+1)
    l, r = (prev+mid)/2, (mid+nex)/2
    assert l < lo < hi < r, (w,y,k,l,lo,hi,r)
    if exponent is not None:
        assert F(2)**exponent < lo < hi < F(2)**(exponent+1)
    if k == 1:
        l, r = 1-r, 1-l
    elif k == 2:
        l, r = (1+l)/2, (1+r)/2
    return (l,r)


def private_strict_feasible(windows):
    """Exact elimination of intercept and slope; tests existence, emits no coefficients."""
    lows, ups = [], []
    for (i,_,p) in windows:
        for (j,q,_) in windows:
            d, rhs = p-q, i-j
            # The intercept interval requires i-L*p-C*p*p < j-L*q-C*q*q.
            if d == 0 and rhs >= 0:
                return False
            if d:
                (lows if d>0 else ups).append((p+q, F(rhs,d)))
    floor, ceiling = None, None
    for sl,low in lows:
        for su,up in ups:
            n, b = su-sl, up-low
            if n == 0:
                if b <= 0:
                    return False
            elif n > 0:
                v = b/n
                ceiling = v if ceiling is None else min(ceiling,v)
            else:
                v = b/n
                floor = v if floor is None else max(floor,v)
            if floor is not None and ceiling is not None and floor >= ceiling:
                return False
    return True


def main():
    start, t = datetime.now().astimezone().isoformat(timespec="seconds"), perf_counter()
    assert private_strict_feasible([(i*i,F(i)-F(1,4),F(i)+F(1,4)) for i in range(1,7)])
    assert not private_strict_feasible([(0,F(0),F(1)),(0,F(1),F(2))])
    screen = (HERE/"screen.json").read_bytes()
    s = json.loads(screen)
    assert s["freeze_sha256"] == hashed((HERE/"FREEZE.md").read_bytes())
    assert s["screen_sha256"] == hashed((HERE/"screen.py").read_bytes())
    assert s["natural_grid_offsets"] == GRID
    block = (HERE/"natural.u32le.gz").read_bytes()
    assert hashed(block) == s["gzip_sha256"]
    b = gzip.decompress(block)
    assert hashed(b) == s["raw_sha256"]
    values = iter_unpack("<III",b)
    certs, seam_count, earliest = 0,0,{}
    mixed = []
    for i,row in enumerate(s["rows"]):
        base = LEFT + ROWLEN*i
        assert base == int(row["z_start"],16)
        samples = []
        exps = row["endpoint_true_exponents"]
        rcnt = 0
        for a, r in enumerate(GRID):
            out = next(values)
            samples.append([rounding(base+r,y,k,exps[int(a!=0)][k] if a in (0,len(GRID)-1) else None)
                            for k,y in enumerate(out)])
            if a == 0:
                head = out
            elif a == len(GRID)-1:
                foot = out
        for k,(zero,one) in enumerate(zip(*exps,strict=True)):
            sk = row["skips_by_binade"].get(ISO[k])
            if zero != one:
                assert sk["reason"] == "crosses_true_binade"
                assert len(sk["seams"]) == abs(zero-one)
                for se in sk["seams"]:
                    za,zb = [int(x,16) for x in se["inputs"]]
                    assert base <= za < zb < base+ROWLEN and zb-za == 1
                    assert abs(se["true_exponents"][1]-se["true_exponents"][0]) == 1
                    for w,y,e in zip((za,zb),se["output_words"],se["true_exponents"],strict=True):
                        rounding(w,int(y,16),k,e)
                        seam_count += 1
            else:
                base_word = (zero+127)*8388608
                if base_word<min(head[k],foot[k]) and max(head[k],foot[k])<base_word+8388607:
                    assert sk is None
                    rcnt += 1<<k
                else:
                    assert sk["reason"] == "rounded_endpoint_cannot_use_two_same_binade_neighbors"
        assert rcnt == row["eligible_by_binade_mask"]
        cs = row["minimal_veto_masks"]
        for mask, c in cs.items():
            ids, lanes = c["nodes"], c["lanes"]
            mask = int(mask)
            assert mask == sum(1<<k for k in set(lanes)) and len(set(ids)) == 4
            assert not any(int(q)!=mask and int(q)&mask==int(q) for q in cs)
            side = c["side_at_first"]
            r = [GRID[j+1] for j in ids]
            x = [samples[j+1][k][(side+n)%2]*(1<<50) for n,(j,k) in enumerate(zip(ids,lanes,strict=True))]
            assert all(q.denominator==1 for q in x) and all(x[j]<x[j+1] for j in range(3))
            w = [1/prod(x[j]-x[k] for k in range(4) if j!=k) for j in range(4)]
            assert [sum(w[j]*x[j]**l for j in range(4)) for l in range(3)] == [0,0,0]
            h = sum(wi*ri for wi,ri in zip(w,r,strict=True))
            v = prod(x[j]-x[k] for k,j in combinations(range(4),2))
            assert h*v == c["determinant"] and (h > 0 if side == 0 else h < 0)
            earliest.setdefault(str(mask),{
                "base":f"{base:08x}",
                "compared_public_z": [f"{base+j:08x}" for j in r],
                "compared_actual_raw": [f"{(base+j-(0x800000 if k==2 else 0)) | (0x80000000 if k==1 else 0):08x}"
                                        for j,k in zip(r,lanes,strict=True)],
                "lanes":[ISO[k] for k in lanes],
                "Q50_mid_ticks":[t.numerator for t in x],
                "selected_mids": ["lower" if (side+n)%2==0 else "upper" for n in range(4)],
                "determinant":c["determinant"]})
            certs += 1
            if mask.bit_count()>1 and mask&rcnt==mask:
                ws = {k:[(r0,*(t * (1<<50) for t in samples[j+1][k])) for j,r0 in enumerate(GRID[1:-1])]
                      for k in set(lanes)}
                items = {ISO[k]:private_strict_feasible(lst) for k,lst in ws.items()}
                assert not private_strict_feasible([e for ls in ws.values() for e in ls])
                mixed.append({"base":f"{base:08x}", "mix":mask, "private_strict_feasible":items})
        expect = sorted(k for k in range(8) if k&rcnt==k and not any(
                        int(q)&k==int(q) for q in cs))
        assert expect == sorted(row["possible_masks"])
    assert len(s["rows"]) == 144 and next(values,None) is None
    n = len(b)//4
    bud = json.loads((HERE/"budget.json").read_bytes())
    assert bud["screen_result_sha256"] == hashed(screen)
    assert bud["budget_script_sha256"] == hashed((HERE/"budget.py").read_bytes())
    assert bud["bank_bytes"] == 7488 and bud["developer_pairs"] == 40368
    assert bud["8KiB_bytes_left_for_all_code_and_exact_closure_and_exp"] == 704
    fam = bud["8KiB_complete_path_ceiling"]["inverse_cut_vetoes_and_binades"]
    assert fam["paid"]["ratio_at_zero"] > 1 and fam["paid"]["uniform_budget_to_reach_0p90"] is None
    out = {"start": start, "end":datetime.now().astimezone().isoformat(timespec="seconds"),
           "wall_seconds":perf_counter()-t,
           "screen_sha256":hashed(screen),"budget_sha256":hashed((HERE/"budget.json").read_bytes()),
           "audit_py_sha256":hashed(Path(__file__).read_bytes()), "RNE_words_independently_verified":n,
           "seam_RNE_words_independently_verified":seam_count, "divided_difference_certificates":certs,
           "scope":"No reference C or target probes executed; analytic 192-bit enclosure, independently "
                   "checked exact midpoints, determinant certificates and routing constraints. "
                   "Pricing receipt bound by hash; its score ratios are hypothetical, not independently timed.",
           "first_witness_of_each_mask":earliest,
           "mixed_masks_private_strict_feasibility_on_same_fixed_samples":mixed,
           "mixed_rows_with_all_private_samples_strict_feasible":sum(
               all(d["private_strict_feasible"].values()) for d in mixed)}
    (HERE/"audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
    print(n, seam_count, certs, len(mixed), out["mixed_rows_with_all_private_samples_strict_feasible"])


if __name__ == "__main__":
    main()
