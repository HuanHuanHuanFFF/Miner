"""Use true cold comparisons only; restore the inner discarded product via x."""
from decimal import Decimal,localcontext
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
from datetime import datetime
import json,struct,os,tempfile,subprocess,ctypes as ct

H=Path(__file__).resolve().parent
OLD=H.parent/"fused-gain"
K=H.parents[4]/".runtime/eik-r01"
bank=(OLD/"bank.bin").read_bytes()
rows=list(struct.iter_unpack("<III",bank))
sha=lambda x:sha256(x).hexdigest()
assert sha(bank)==json.loads((OLD/"host.json").read_bytes())["files"]["bank.bin"]
assert sha((K/"template.c").read_bytes())=="3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"


def signed(a):
    return (a+2**31)%2**32-2**31


def coeff(i,row):
    b,a,d=row
    if not d:
        assert b==a==0
        return [0]*4
    e=i//128-1
    z=i*65536+32768
    with localcontext() as ctx:
        ctx.prec=70
        m=Decimal(8388608+z%8388608)*Decimal(2)**(e-23)
        y=F((-m).exp())
    B=next(j for j in range(-1,-16,-1) if F(2)**j<=y)
    Y=y*2**(28-B)
    r=F(signed(z<<10),2**32)
    k=F(1,128)
    L=signed(b-(b%256)*z)
    A=a-2**32*round(F(a+r*L,2**32))
    l=-32768*(b%256)
    u=-F(2)**(e-8)
    q=[Y*u-k*(A-F(1,2))-2*r*k*L-r*r*l,Y*u*u/2-k*k*L-2*r*k*l,
       Y*u**3/6-k*k*l,Y*u**4/24]
    out=[round(x*16384) for x in q]
    assert min(out)>=-32768 and max(out)<32768,(i,out)
    return out


def build(data):
    parent=(OLD/"core.c").read_text().split("uint32_t span(")[0]
    tb="static const struct cell bank[512]={\n"+"".join(" {%du,%du,%du},\n"%r for r in rows)+"};\n"
    patch="static const struct patch cor[512]={\n"+"".join(" {"+",".join(map(str,r))+"},\n" for r in data)+"};\n"
    return (parent.replace("/* TABLE */",tb)+(H/"check.c").read_text().replace("/* PATCH */",patch)).encode()


def run(data,verify):
    code=build(data)
    if verify:
        (H/"probe.c").write_bytes(code)
    with tempfile.TemporaryDirectory(dir=H) as td:
        obj=Path(td)/"host.dll"
        subprocess.run(["gcc","-std=c11","-O2","-ffreestanding","-fno-builtin","-shared",
            "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-include",str(K/"eik.h"),
            "-x","c","-",str(K/"template.c"),"-o",str(obj)],input=code+(H/"driver.c").read_bytes(),
            env=dict(os.environ,TMP=td,TEMP=td,TMPDIR=td),cwd=td,check=True,timeout=20)
        lib=ct.CDLL(str(obj))
        try:
            s=(ct.c_int32*8192)();t=(ct.c_uint32*1280)()
            lib.run.restype=ct.c_uint32
            status=lib.run(int(verify),s,t)
            assert status==0,hex(status)
            return [list(s[n:n+16]) for n in range(0,8192,16)],[list(t[n:n+5]) for n in range(0,1280,5)]
        finally:
            import _ctypes
            _ctypes.FreeLibrary(lib._handle)


if __name__=="__main__":
    start=datetime.now().astimezone().isoformat()
    data=[coeff(i,row)+[0,0] for i,row in enumerate(rows)]
    stats,_=run(data,False)
    for i,r in enumerate(stats):
        if not rows[i][2]:
            continue
        lo,hi=r[8]+1,r[9]
        cut=min(lo,hi)
        width=max(lo-hi,0)
        assert -32768<=cut<32768 and width<65536
        data[i][4:]=cut,width
    check,bins=run(data,True)
    assert all(a[:12]==b[:12] for a,b in zip(stats,check))
    totals=list(map(sum,zip(*bins)))
    assert sum(totals)==33554432 and totals[0]==30782039
    fails=[sum(r[j]>=r[j+1] for r in stats) for j in (0,4,8)]
    print("conflict rows",fails,"path counts",totals)
    out={"start":start,"end":datetime.now().astimezone().isoformat(),"coeffs":data,"extrema":check,
         "paths":["hot","keep","decrement","unresolved","seam"],"bins":bins,"totals":totals,
         "conflict_rows":fails,"source":sha((H/"probe.c").read_bytes()),"parent":sha(bank)}
    (H/"report.json").write_bytes((json.dumps(out,indent=1)+"\n").encode())
