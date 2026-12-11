"""Close the opposite residual cases from the primary and independent proofs."""
from pathlib import Path
import json
from natural import HERE, L, M, S, N, D, decode, sha, stamp, dump
from audit import pass_stride, pass_smooth, contains, span


def main():
    start=stamp()
    evidence={p: (HERE/p).read_bytes() for p in ("screen.json","audit.json")}
    primary,audit=map(json.loads,evidence.values())
    assert primary["script_sha256"]==sha((HERE/"screen.py").read_bytes())
    assert audit["script_sha256"]==sha((HERE/"audit.py").read_bytes())
    # Primary leaves only the two high tanh binades. Use exact monotonicity, even
    # if a rounded endpoint is exactly a power of two (not an interpolation patch).
    leftover={(row["function"],int(row["base"],16)) for row in primary["lanes"]
              if row["hits_max"][3]}
    assert leftover=={("tanh",0x41000000),("tanh",0xc1000000)}
    monotone=[]
    independent_left=[]
    extra=[]
    for f,w,ys in decode():
        if (f,w) in leftover:
            x,y,z,q=ys[0],ys[4*129-1],ys[32*129],ys[-1]
            assert x<=y<z==q and z-x<64
            monotone.append({"first":f"{w:08x}","ranks":[f"{v:08x}" for v in (x,y,z,q)]})
        for j in range(L):
            grid=[(ys[i+j],ys[i+j+1]) for i in range(0,len(ys),129)]
            current=[]
            for r in range(4):
                if pass_stride(grid,r) and pass_smooth(grid,r):
                    current.append(r)
                    assert f=="sigmoid" and w==0x3d000000
                    # (2,-3,0,1) eliminates 1 and k; coefficient of k^2 is 6.
                    iv=span(grid,[(r,2),(r+32,-3),(r+96,1)],12)
                    assert not contains(iv,64)
                    extra.append(iv)
            if current:
                assert len(current)==4
                independent_left.append(j)
    assert len(independent_left)==audit["direct"]["strips_with_4_possible_classes"]==128
    assert len(extra)==audit["direct"]["not_vetoed_classes"]==512
    recovered=sum(row["hits_max"][3] for row in primary["lanes"] if row["function"]=="tanh")
    assert primary["forced_misses"][3]+recovered==54*N==audit["forced_misses"]+128*128*512
    record={"started":start,"finished":stamp(),"source_sha256":sha(Path(__file__).read_bytes()),
        "inputs_sha256":{p:sha(b) for p,b in evidence.items()},"tanh_monotone":monotone,
        "independent_extra_sigmoid_strips":len(independent_left),
        "extra_sigmoid_2_minus3_0_1_interval_hull":[min(x[0] for x in extra),max(x[1] for x in extra)],
        "guard_s5_forced_misses":54*N,"guard_s5_hits_max":0}
    print(record)
    dump("closure.json",record)


if __name__=="__main__":
    main()
