"""Independent finite audit of both integer guards, seam and retained trace."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
import struct


HERE=Path(__file__).resolve().parent
Q=16384
E=8066


def digest(x):
    return sha256(x).hexdigest()


def main():
    r=json.loads((HERE/"receipt.json").read_bytes())
    # Exhaust the entire periodic input remainder to each rounding chart,
    # independent of any logistic coefficients or reference inputs.
    cert={}
    for s in (1,2,3,4):
        d=1<<s
        per=d*Q
        full,half=0,0
        for v in range(per):
            n=v+per//2
            # True value is strictly between (v-E)/Q and (v+E)/Q.
            lo=(n-E)//per
            hi=(n+E-1)//per
            if (((n%per)-E)&0xffffffff)<=per-2*E:
                assert n//per==lo==hi
                full+=1
            fused=(v>>13)+d+1
            if (fused&(2*d-1))>=2:
                assert fused//(2*d)==lo==hi
                half+=1
        assert full==per-(2*E-1) and half==per-Q
        cert[str(d)]={"all_states_checked":per,"full_accept_states":full,"half_accept_states":half}
    # Both grids must give the same boundary word even when the approximation
    # selects the other chart; this includes a superset of the mismatch region.
    seam=(1<<25)*Q
    for tick in range(seam-Q//2,seam+Q//2+1):
        for bank in (0,1):
            p=Q<<(1+bank)
            got=((123+bank)<<23)+(tick+p//2)//p
            assert got==0x3e800000
    for mode in ("split","generic","half"):
        assert digest((HERE/f"pre-round-{mode}.c").read_bytes())==r[f"{mode}_c_sha256"]
    t=r["targets"]
    a=t["archive"]
    z=(HERE/a["file"]).read_bytes()
    tape=gzip.decompress(z)
    assert digest(z)==a["gz_sha256"] and digest(tape)==a["raw_sha256"]
    p=0
    traced=0
    for shape in t["shapes"].values():
        for arch in shape.values():
            assert arch["readonly_code_table_sections"][".rodata"]==8192
            for case in arch["lanes"].values():
                b,e=case["raw_offset"],case["raw_size"]
                assert b==p and digest(tape[b:b+e])==case["raw_sha256"]
                p+=e
                q=list(struct.iter_unpack("<III",tape[b:b+e]))
                traced+=len(q)
                grid=q[:t["grid_count_per_lane"]]
                for k,items in (("domain_grid",grid),("accepted",[j for j in grid if j[1]>1]),
                                ("unresolved",[j for j in grid if j[1]==1]),
                                ("outside",[j for j in q if j[1]==0])):
                    v=case[k]
                    assert len(items)==v["n"]
                    assert sum(c for _,_,c in items)/len(items)==v["mean"]
    assert p==len(tape)
    entry={"strict_interval_guard_census":cert,"seam_ticks_on_both_grids":Q+1,
           "trace_records":traced,"trace_raw_bytes":p,
           "sources_and_trace_mismatch":0,"all_passed":True}
    (HERE/"audit-receipt.json").write_text(json.dumps(entry,indent=2)+"\n",encoding="ascii")
    print(json.dumps(entry))


if __name__=="__main__":
    main()
