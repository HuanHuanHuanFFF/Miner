"""Small replay of the forced-chart certificate found during independent review."""

from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path

from audit import bracket, candidates, flags, fp, inv, power, sha, true_box
from screen import HERE


def run():
    rows = [(0x4011860d,15,0),(0x40118a64,15,4),(0x40118186,23,5),
            (0x40118079,23,19),(0x40118098,7,1),(0x401185f0,19,2),
            (0x40118284,19,3),(0x401181f1,11,8),(0x4011858a,19,18),(0x401184ca,21,21)]
    context = (-2,1,-4,3,-4,-1,-1)
    witness = []
    for w,a,m in rows:
        el,eh,y = true_box(w)
        z = flags(w)
        assert z["chart"]==0 and (z["active"],z["tag"])==(a,m)
        assert (z["p26_exp"],power(fp(w)),*(power(fp(v)) for v in y))==context
        lo,hi=sorted(bracket(el,eh,1,26)[:2])
        missing=[]
        for i,v in enumerate(y):
            l,h=sorted(inv(i,(fp(v)+fp(v+j))/2) for j in (-1,1))
            if lo<l<=el**2<=eh**2<=h<hi:
                missing.append(i)
        assert missing
        witness.append({"zword":f"{w:08x}","active":a,"required":m,
                        "alternate_C_closed_box_misses":missing,
                        "compatible_E_labels":sorted(candidates(a,m))})
    assert all(set(a["compatible_E_labels"]).isdisjoint(b["compatible_E_labels"])
               for a,b in combinations(witness,2))
    wa,wb=0x3d11806a,0x3d118ab6
    aa,ab=flags(wa),flags(wb)
    key=lambda w,v:(v["chart"],v["p26_exp"],w>>23,*(y>>23 for y in v["y"]))
    assert key(wa,aa)==key(wb,ab) and aa["active"]==ab["active"]==17
    assert aa["tag"]==16 and ab["tag"]==1
    assert aa["cuts"][4]<aa["cuts"][0] and ab["cuts"][0]<ab["cuts"][4]
    return {"driver_sha256":sha(Path(__file__).read_bytes()),
            "references":{n:sha((HERE/n).read_bytes()) for n in ("screen.json","codebook.json","audit.json","audit.py")},
            "common_binades":[*context],"natural_lower_bound_given_free_chart_choice":len(witness),
            "forced_E_witnesses":witness,"same_context_and_ordinal_different_flags":
                [[f"{wa:08x}",17,1,16],[f"{wb:08x}",17,1,1]],
            "scope":"Fixed endpoint-selector codebook even conditioned on chart and binades; excludes neither mantissa-dependent decoders nor internal cut ranks."}


if __name__=="__main__":
    b=run()
    (HERE/"context-veto.json").write_bytes((json.dumps(b,indent=2)+"\n").encode("ascii"))
    print("PASS",b["natural_lower_bound_given_free_chart_choice"],"forced E-chart disjoint requirements")
