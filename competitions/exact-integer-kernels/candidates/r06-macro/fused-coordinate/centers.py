"""Separate the real inverse seam rounded to an input from a returned exponent switch."""
from decimal import Decimal as D,localcontext
import json
from test import native,FN
from design import N,S,HERE,sha,save


def run():
    parent = json.loads((HERE/"edge_audit.json").read_bytes())
    rows = []
    extra = []
    with native() as (lib,_), localcontext() as c:
        c.prec = 94
        for f,w,e in parent["cuts"]:
            m = D(2)**e
            # sigma(-x)=m or tanh(x)=m. The high precision inverse only
            # designates a grid center. Compare outputs with the fixed oracle.
            x = (1/m-1).ln() if f==1 else ((1+m)/(1-m)).ln()/2
            r = (w%S>>23)-127
            b = (w&~(N-1))+x*D(2)**(23-r)-N
            j = round(b)
            counts = []
            for mid in (w,j):
                h = 0
                for t in range(mid-3,mid+4):
                    y = getattr(lib,"eik_"+FN[f])(t)
                    a = lib.fused(t,f,3)
                    assert a in (0,y) and lib.closed(t,f)==y
                    h += int(a!=0)
                    if abs(t-w)>3:
                        extra.append([f,t,a,y])
                counts.append(h)
            rows.append([f,e,w,j,*counts])
    return {"driver":sha("centers.py"),"parent":sha("edge_audit.json"),
            "columns":"function exponent first_new_return nearest_input_to_inverse accepted_first accepted_nearest",
            "accepted":[sum(r[i] for r in rows) for i in (-2,-1)],"rows":rows,"new_fn_w_hit_true":extra}


if __name__=="__main__":
    d = run()
    save("centers.json",d)
    print(d["accepted"],len(d["new_fn_w_hit_true"]))
