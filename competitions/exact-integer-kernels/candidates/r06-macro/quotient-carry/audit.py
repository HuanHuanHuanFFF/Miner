"""Distinguish an unsuitable fitted numerator from an impossible carry window."""

import gzip
import json
from pathlib import Path

import numpy as np

from synth import FINE, HERE, MASK, PIN, REF, cyc, fit, output_words, save, sha


def small_words():
    """Check both necessary-and-sufficient conditions with Python exact division."""
    counts={}
    for C in (2,4,8,16,32,64):
        n_good=n_bad=0
        for d in range(C):
            for n in range(4*C*C):
                q,r=divmod(n,C)
                p=q*d
                a=(r+p<2*(C-d))
                b=((q-1)*d<=C+r)
                assert a==((q+int(r+p>=C-d))==n//(C-d))
                assert b==((q-int(r<p))==n//(C+d))
                n_good+=a+b
                n_bad+=2-a-b
        counts[C]={"within_one":n_good,"outside_one":n_bad}
    return counts


def replay_carry_constraint(f,row,W):
    """Fold the exact carry's validity into the numerator bounds, no new ramp."""
    lane,w=row["lane_index"],int(row["start"],16)
    y=output_words(f,lane,w,W)
    assert sha(y.tobytes())==row["output_stream_sha256"]
    orient=-1 if lane in (1,3) else 1
    t=np.arange(W,dtype=np.int64)
    target=orient*(y.astype(np.int64)-int(y[0]))-row["carrier"]*t
    C=1<<row["divisor_log2"]
    d=row["divisor_ramp_coefficient"]*t//65536
    minus=row["subtract_ramp"]
    den=C-d if minus else C+d
    L=target*den
    H=np.minimum((target+1)*den-1,MASK)
    assert np.all((L<=row["A"]+row["B"]*t)&(row["A"]+row["B"]*t<=H))
    if minus:
        L=np.maximum(L,np.maximum(target-1,0)*C)
        # r+q0*d < 2D <= 2C, and C <= 2^30, so no extra wrap constraint.
    else:
        H=np.minimum(H,(target+2)*C-1)
        # At d=0 p=0; replacing zero by 1 here imposes no extra constraint.
        H=np.minimum(H,(MASK//np.maximum(1,d)+1)*C-1)
    solution,cuts=fit(L,H,t)
    data={"lane":row["lane"],"start":row["start"],"original_A_B":[row["A"],row["B"]],
          "output_stream_sha256":row["output_stream_sha256"],"new_A_B":solution}
    if solution is None:
        lo,hi=cuts["endpoint_slope_limits"]
        for i,j,h,k in cuts.get("slope_halfspaces_i_j_d_rhs",[]):
            assert h==i-j and int(L[i]-H[j])==k
            if h>0:
                lo=max(lo,(k+h-1)//h)
            elif h<0:
                hi=min(hi,k//h)
            elif k>0:
                lo=hi+1
        assert lo>hi
        return data|{"veto":cuts}
    A,B=solution
    n=A+B*t
    q,r=n//C,n%C
    p=q*d
    v=q+((r+p)>=den) if minus else q-(r<p)
    assert np.all(v==target) and int(n.max())<=MASK and int(p.max())<=MASK
    assert not minus or int((r+p).max())<=MASK
    return data


def main():
    assert sha(REF.read_bytes())==PIN
    raw, receipt=(HERE/"synth.json").read_bytes(),(HERE/"check.json").read_bytes()
    s,c=map(json.loads,(raw,receipt))
    assert c["synth_sha256"]==sha(raw)
    blob=(HERE/"trace.jsonl.gz").read_bytes()
    assert sha(blob)==c["target"]["trace_sha256"]
    assert len(gzip.decompress(blob).splitlines())==c["target"]["trace_rows"]
    guard=small_words()
    w=[r for r in s["designs"][str(FINE)]["rows"] if r["status"]=="one_correction_wrong"]
    assert len(w)==3
    with cyc.build() as (f,env):
        obs=[replay_carry_constraint(f,r,FINE) for r in w]
    ans={"status":"PASS","scope":"one-carry constraint inside exact RNE numerator fit, no change to denominator or bank",
         "driver_sha256":sha(Path(__file__).read_bytes()),
         "synth_sha256":sha(raw),"check_sha256":sha(receipt),
         "small_limb_exact_division_comparison":guard,
         "three_complete_fixed_ramp_refits":obs,"fixed_exact_c_calls":len(w)*FINE,
         "refit_successful_rows":sum(x["new_A_B"] is not None for x in obs)}
    save("audit.json",ans)
    print("refit successful rows:",ans["refit_successful_rows"])


if __name__=="__main__":
    main()
