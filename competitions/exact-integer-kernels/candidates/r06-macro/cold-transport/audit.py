"""Independent check of the order-conflict certificates, not another search."""
from decimal import Decimal, localcontext
import json
from lift import H,rows,sha


def check():
    data=json.loads((H/"report.json").read_bytes())
    n=0
    fails=[0]*3
    def s(a):
        return (a+2**31)%2**32-2**31
    for i,(B,A,P) in enumerate(rows):
        if not P:
            continue
        for j in range(3):
            lower,upper,wl,wh=data["extrema"][i][4*j:4*j+4]
            fails[j]+=lower>=upper
            for w,q,bit in ((wl,lower,1),(wh,upper,0)):
                w%=2**32
                z=w-0xbf000000
                assert z//65536==i
                x=s(w*1024)
                h,r=divmod(x*s(B-z*(B%256)),2**32)
                k,t=divmod(x*s(A+h),2**32)
                p=(P+k)%2**32
                assert p%32<=1
                v=(p%2-1)*16384+t//262144
                if j:
                    v+=x*(r-2**31)//2**50
                if j==2:
                    a,b,c,d,cut,width=data["coeffs"][i]
                    u=z%65536-32768
                    for y in (c,b,a,0):
                        d=y+d*u//32768
                    v+=d
                assert v==q
                y=0x39800000+p//32-bit
                exp=y//8388608-127
                arg=Decimal((w%8388608)+8388608)*Decimal(2)**(w//8388608-406)
                rr=(-arg).exp()*Decimal(2)**(23-exp)-(8388608+y%8388608)
                assert abs(rr)<Decimal("0.499999999999999999999")
                n+=1
    assert fails==data["conflict_rows"]
    out={"extrema_verified":n,"conflict_rows":fails,"report":sha((H/"report.json").read_bytes())}
    (H/"audit.json").write_bytes((json.dumps(out,indent=2)+"\n").encode())
    print(out)


with localcontext() as ctx:
    ctx.prec=80
    check()
