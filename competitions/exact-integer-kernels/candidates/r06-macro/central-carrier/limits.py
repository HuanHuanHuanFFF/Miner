"""Three-point obstruction for moving signed origins; exact dyadic inputs."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json

M,S,R=1<<23,1<<31,8191
HERE=Path(__file__).resolve().parent


def target(n):
    with localcontext() as c:
        c.prec=65
        x=(-2*D(n)/M).exp()
        l,h=F(x.next_minus()),F(x.next_plus())
    return [M*(2*(1-v)/(1+v)-1) for v in (h,l)]


def obstruction(i):
    g=1<<(i//512)
    center=(M+(i%512)*16384)*g
    lo,y,hi=[target(center+r*g) for r in (-R,0,R)]
    # Secant slope s and scaled curvature a of the exact function, in rank units.
    s=[(hi[k]-lo[1-k])/(2*R) for k in range(2)]
    a=[(2*y[k]-hi[1-k]-lo[1-k])*M/(2*R*R) for k in range(2)]
    return max(F(0),a[0]-s[1],s[0]-a[1])


def fail(gap,q):
    # Even an error paid at all three points cannot compensate a larger gap.
    base=F(S+4096,M)
    unit=F(1,R)+F(2*M,R*R)
    return (1<<q)*(gap-unit/64)>base+unit*F(9,2)


if __name__=="__main__":
    gap={i:obstruction(i) for i in range(1024) if i%512}
    stats={}
    for q in range(9,16):
        stats[q]=[[i for i,d in gap.items() if i//512==e and fail(d,q)] for e in (0,1)]
        print(q,[len(b) for b in stats[q]])
    doc={"script":sha256(Path(__file__).read_bytes()).hexdigest(),
         "assumption":"signed i32 U, same nonwrapping u and two shifts 13+10, arbitrary slope and constant, uniform absolute error <= Q/64 at all natural offsets with Q=2^q",
         "radius":R,"gap_rank_floor_micro":{i:(d*10**6)//1 for i,d in gap.items()},
         "impossible_by_q":stats}
    (HERE/"limits.json").write_bytes((json.dumps(doc,indent=2)+"\n").encode())
