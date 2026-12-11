"""Exact-c witness tests on complete signed-binade contracts, not scored inputs."""
from collections import Counter
import json
from math import comb
from layout import FN,HERE,SIGN,flat_build
from budget import calculate,load


def spaced(residues,modulus):
    # Circular non-neighbours, so no pair of them lies in a 2-point arc.
    if modulus<=2:
        return []
    seq=sorted(set(residues))
    out=[]
    for z in seq:
        if not out or z-out[-1]>=2:
            out.append(z)
    if len(out)>1 and (out[0]-out[-1])%modulus<2:
        out.pop()
    return out


def shift_graph(ys,smax,b):
    # On step 2^h, total right-shift loss b per source->output path.
    for h in range(21,max(15,b-1),-1):
        assert b<=h
        step=1<<(h-16)
        for d in range(1,min(7,127//step)+1):
            v=min(32-b,d*(h-b)+d-d.bit_count())
            if v<=smax+d-1:
                continue
            modulus=1<<(v-smax)
            coeff=[(-1)**(d-j)*comb(d,j) for j in range(d+1)]
            for i in range(128-step*d):
                y=ys[i:i+step*d+1:step]
                z=sum(a*c for a,c in zip(y,coeff,strict=True))
                if min(z%modulus,(-z)%modulus)>=1<<(d-1):
                    return {"h":h,"d":d,"v":v,"i":i,"y":y,"delta":z,
                            "modulus":modulus,"max_distance":(1<<(d-1))-1}


def parallel_shifts(ys,smax):
    # R = P(w) + sum D_j(w)*shift_j(Q_j(w)), arbitrary rowwise low polys.
    # For step 2^h, h>=16, Q_j is affine modulo 2^32; shifted differences
    # can assume <=4 values. P,D_j are constant modulo 2^h.
    best={"non_neighbours":[]}
    for h in range(max(16,smax+2),23):
        stride=1<<(h-16)
        modulus=1<<(h-smax)
        for lg_gap in range(h-16,7):
            step=1<<lg_gap
            for start in range(stride):
                # Only one coset per certificate: P,D must stay constant mod 2^h.
                # On that coset Q is affine even for a longer fixed gap.
                indices={}
                for i in range(start,128-step,stride):
                    r=(ys[i+step]-ys[i])%modulus
                    indices.setdefault(r,i)
                z=spaced(indices,modulus)
                if len(z)>len(best["non_neighbours"]):
                    best={"h":h,"index_gap":step,"modulus":modulus,
                          "non_neighbours":z,"indices":[indices[r] for r in z]}
    return best


def main():
    report,trace=load(flat=True)
    layout=flat_build()
    lanes=[]
    for f in FN:
        for i,(t,_,w,k,kind) in enumerate(layout[f][1]):
            if kind!="varying":
                continue
            assert t>=SIGN and k==23
            y=[trace[f,w+(j<<16)][2] for j in range(128)]
            y1=trace[f,w+(1<<23)-1][2]
            span=abs(y1-y[0])
            assert 0<span<SIGN
            smax=32-span.bit_length()
            assert 1<=((t>>16)&31)<=smax
            dag=shift_graph(y,smax,16)
            two=parallel_shifts(y,smax)
            n=len(two["non_neighbours"])
            lanes.append({"f":f,"i":i,"first":f"{w:08x}","end_ranks":[y[0],y1],
                          "smax":smax,"dag16":dag,"parallel":two,
                          "reject":{"dag16":bool(dag),"sum1":n>4,"sum2":n>16,
                                    "adaptive_dag16_or_sum2":bool(dag) and n>16}})
    results={}
    for key in lanes[0]["reject"]:
        reject={f:{r["i"] for r in lanes if r["f"]==f and r["reject"][key]} for f in FN}
        pricing=calculate(reject,flat=True)
        results[key]={"counts":[len(reject[f]) for f in FN],
                      "center_signed_rows":[sum(122<=(i&255)<=130 for i in reject[f]) for f in FN],
                      **pricing}
        print(key,results[key]["counts"],results[key]["center_signed_rows"],
              [round(v[0],6) for v in pricing["reject_mass"][:3]],
              round(pricing["exit_at_tag_old_body_plus_1_front_bytes_only"],6),
              round(pricing["free_miss_free_choose_success_unpaid_R_front_bytes_only"],6))
    doc={"flat_trace_sha256":report["trace_sha256"],"functions":FN,
         "total_varying":dict(Counter(r["f"] for r in lanes)),
         "summary":results,"rows":lanes}
    (HERE/"witness.json").write_bytes((json.dumps(doc,indent=2)+"\n").encode("ascii"))


if __name__=="__main__":
    main()
