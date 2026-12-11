"""Diagnose disabled rows without enumeration of input words or growing the atlas."""
import json
from collections import Counter
from fractions import Fraction as R

from tanh_atlas import H, K, LO, HERE, U32, WARP_STEP, tanh_bounds
from tanh_split import PARTS


def reachable(s, ip, cls, bottom, top):
    """Exact existence of a low-half lift in the decode band, ignoring phase."""
    w = cls << 14
    u, v = sorted((ip+s*w, ip+s*(w+16383)))
    assert (v-u) % abs(s) == 0
    for wrap in range(u>>32, (v>>32)+1):
        a = max(u,bottom+(wrap<<32))
        b = min(v,top+(wrap<<32))
        if a <= b and (b-u)//abs(s) >= -((u-a)//abs(s)):
            return True
    return False


def diagnose(w, b, q, guard, classes):
    n, rad = 1<<b,1<<(b-1)
    F,Q = 1<<(q-15),1<<q
    a0,a1 = tanh_bounds(w)[0],tanh_bounds(w+n-1)[1]
    if a0 < R(1,2) <= a1:
        return "output_binade"
    c = w+rad
    yl,yh = tanh_bounds(c)
    ulp_ratio = 2 if a1 < R(1,2) else 1
    dl,dh = [(1-y*y)*ulp_ratio for y in (yh,yl)]
    s0 = round(((dl+dh)/2-1)*(Q//F))
    guard_ok = band_ok = False
    for cls,k in classes.items():
        g = [round(F*k*R((2*r+WARP_STEP-1)**2,4*H))
             for r in range(-rad,rad,WARP_STEP)]
        l,h = -F*rad-max(g),F*(rad-1)-min(g)
        e_class = max(abs(y*dd-(dd-1)*k) for y in (yl,yh) for dd in (dl,dh))
        e_warp = R(1,2*F) + abs(k)*rad*(WARP_STEP-1)/H
        for s in (s0,s0-1,s0+1):
            if not -32768 <= s <= 32767 or s==0:
                continue
            s_err = max(abs(dd-1-R(s*F,Q)) for dd in (dl,dh))
            err = (R(2*rad**3,3*H**2) + e_class*rad*rad/H
                   + max(abs(dl-1),abs(dh-1))*e_warp + s_err*R(max(abs(l),abs(h)),F))
            if int(min(R(1,64),guard-err)*Q)-1 < 0:
                continue
            guard_ok = True
            lower,upper = sorted((s*l,s*h))
            a,b = max(0,-lower),min(U32,U32-upper)
            ip = (s * (((s&65535)<<16) + F*c-128)) & U32
            band_ok |= a <= b and reachable(s,ip,cls,a,b)
    return ("no_analytic_margin" if not guard_ok else
            "no_no_wrap_lift" if not band_ok else "nearby_phase_not_available")


def main():
    findings = {}
    for name in ("tanh-atlas","tanh-split"):
        src = json.loads((HERE/f"{name}.json").read_text())
        specs = (PARTS if name=="tanh-split" else
                 ((0,1<<23,12,20,R(5,64),dict(enumerate(K)),0),))
        rows_so_far = 0
        grouped = []
        for index,(lo,hi,b,q,guard,classes,_) in enumerate(specs):
            dropped = (src["partitions"][index]["disabled_rows"] if name == "tanh-split"
                       else map(int,src["disabled_rows"]))
            row_cats = {
                j: diagnose(LO + lo + ((j-rows_so_far)<<b), b,q,guard,classes)
                for j in dropped
            }
            grouped.append({"start":lo,"stop":hi,"counts":Counter(row_cats.values()),"rows":row_cats})
            rows_so_far+=(hi-lo)>>b
        findings[name]={"candidate_sha256":src["sha256"],"parts":grouped}
    receipt = {"scope":"disabled-row diagnostics for s0±1 and the prescribed two-class-bit phase-window family",
               "findings":findings}
    (HERE/"tanh-lift-audit.json").write_bytes((json.dumps(receipt,indent=2)+"\n").encode("ascii"))
    print({n:[p["counts"] for p in s["parts"]] for n,s in findings.items()})


if __name__ == "__main__":
    main()
