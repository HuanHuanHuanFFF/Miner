"""Disjoint modular obstructions on natural words. Private coefficients/free linear term."""
import gzip
from pathlib import Path
import struct
from design import HERE, HI,M,K,N,S,U,sha,stamp,dump,ordinate

STEP=512
P=16
MOD=P*512
Q=1<<30


def rank(i):
    a,b,_,e=ordinate(i*STEP)
    offset=32*((126+e)*M-K)
    scale=1<<(28-e)
    u=offset*Q+Q*scale*a//U
    assert u==offset*Q+Q*scale*b//U
    return u


def exclusions(y,i,end):
    # An arbitrary real linear+constant and integer quadratic term a/M,
    # even with arbitrary extra multiples of 512 at each natural word.
    candidates=None
    for k in range(1,(end-i+1)//2):
        d=P*(y[i]-2*y[i+k]+y[i+2*k])
        # Rounding each rank down to Q30 costs <2/Q on each side in a second difference.
        if candidates is None:
            mid=d//Q
            candidates=[a%MOD for a in range(mid-130,mid+131)]
        candidates=[a for a in candidates if abs((d-Q*a*k*k+Q*MOD//2)%(Q*MOD)-Q*MOD//2)
                    <=128*Q+2*P]
        if not candidates:
            return i+2*k
    return None


def main():
    start=stamp()
    y=[rank(i) for i in range(4*M//STEP)]
    data=gzip.compress(struct.pack(f"<{len(y)}q",*y),mtime=0)
    (HERE/"rank.q30.gz").write_bytes(data)
    spans=[]
    count=[]
    # Gift every seam row as an unrestricted gap. Count mandatory cuts only in
    # stretches which never cross one of the 11 seams.
    for e in (2,1,0,-1):
        a=(2-e)*M//STEP
        last=a+M//STEP
        prior=len(spans)
        while a<last:
            if ordinate(a*STEP)[-1]!=ordinate((a*STEP//N+1)*N-1)[-1]:
                a+=N//STEP
                continue
            end=a+N//STEP
            while end<last and ordinate(end*STEP)[-1]==ordinate(end*STEP+N-1)[-1]:
                end+=N//STEP
            while a<end:
                j=exclusions(y,a,end)
                if j is None:
                    break
                spans.append((a,j))
                a=j+1
            a=end
        count.append(len(spans)-prior)
    data2=gzip.compress(b"".join(struct.pack("<II",*r) for r in spans),mtime=0)
    (HERE/"cuts.u32le.gz").write_bytes(data2)
    print(start,stamp(),count,len(spans),8*(len(spans)+1))
    dump("capacity.json",{"started":start,"finished":stamp(),"driver":sha(Path(__file__).read_bytes()),
        "source":sha((HERE/"design.py").read_bytes()),"ordinals_q30":sha(data),
        "rank_count":len(y),"cuts_by_e_2_1_0_minus1":count,"cuts":len(spans),
        "cuts_digest":sha(data2),"bytes_8_per_piece":8*(len(spans)+1)})


if __name__=="__main__":
    main()
