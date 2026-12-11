"""Certify the actual two polynomial spaces on raw e=0 inputs."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
import json
from math import factorial
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
N,Q,U,S=65536,32768,1<<32,1<<31
LO=0x3f800000
BASE=(0x40000000,0x3e000000,0x3f000000,0x3d900000,0x3f000000,0xbf000000)
ARCH=("rv32im","thumbv6m")
FN=("exp","sigmoid","tanh")
MODES=("four","three")


def digest(raw):
    return sha256(raw).hexdigest()


def sha(name):
    return digest((HERE/name).read_bytes())


def save(name,state):
    (HERE/name).write_bytes((json.dumps(state,indent=2)+"\n").encode("ascii"))


def parent():
    folder=HERE.parent/"payload-base"
    module=folder/"synth.py"
    assert sha(folder/"SHA256SUMS")=="b4a46b56df1fddfda3de215077e607d1bf2a8c95d71be53694481e5530c95924"
    assert sha(module)=="24f59e1fd35aa11e711ad0276d369a7016e02eab4bb66a7c60ad1bdfa6e23d0c"
    spec=util.spec_from_file_location("father",module)
    lib=util.module_from_spec(spec)
    spec.loader.exec_module(lib)
    return lib


def index(compact,f,w):
    if compact and f==2:
        return 512+((w>>16)&127)
    return 256*f+(((w^(w<<8))>>24)&255)


def cell(f,sign,j,par,engine,polys):
    g=min(4,2*f+sign)
    w=LO+j*N
    raw=w+sign*S
    ix=[index(z,f,raw) for z in (0,1)]
    assert ix==[index(z,f,raw+N-1) for z in (0,1)]
    row={"f":f,"w":raw,"index":ix}
    xs=par.project(g,w,engine)+par.project(g,w+N-1,engine)
    lo,hi=min(xs),max(xs)
    E=par.exponent(lo)
    if E!=par.exponent(hi):
        row["status"]=["seam"]*2
        return row,[(0,)*4,(0,)*3]
    mid=par.project(g,w+Q,engine)
    scale=1<<(31-E)
    def coef(i,vs):
        return [sum(c*vs[k if c>=0 else 1-k]**a for a,c in enumerate(polys[g][i]))
                *scale/F(factorial(i)*256**i) for k in (0,1)]
    p=[coef(i,mid) for i in range(4)]
    rem=max(map(abs,coef(4,[lo,hi])))
    A=par.single(round(x/Q) for x in p[1])
    mscale=F(1,16) if f==0 else F(1,8) if f==2 else F(0)
    third=[x-A*mscale for x in p[3]]
    drift=max(map(abs,third))/4
    L=par.single(round((x-A*Q+F(3,4)*z)*Q)+Q//2 for x,z in zip(p[1],third))
    B=par.single(round(x) for x in p[0])
    off=((126+E)<<23)+(S if g==4 and sign else 0)
    row.update({"a":A,"exp":E,"t3_micro":int(drift*10**6)+1,"tail_micro":int(rem*10**6)+1,
                "status":[],"errors":[],"bounds":[]})
    choices=[]
    for compact in (0,1):
        base=BASE[2*f+sign] if compact else ((off+(B>>8)-(1<<22))&0xffff0000)|(A&65535)
        c0=B+((off-base)<<8)+136
        ideal=[x*Q+Q//2 for x in p[2]]
        C=par.single((round((x-(A&65535))/N)*N+(A&65535)) if compact else round(x) for x in ideal)
        # Quantizing the centered quadratic in units of 2^16 deliberately
        # loses up to one tick. For the 4-word version that cost is 1/(2Q).
        quant=F(1,2)+F(1,2*Q)+max(abs(x-C) for x in ideal)/Q
        error=quant+drift+rem+2+F(1,Q)
        term=abs(A)*Q
        v2=abs(C)+int(term*mscale)
        v1=abs(L)+((v2+Q-1)//Q)*Q
        v0=((v1+Q-1)//Q)*Q
        width=term+v0//Q
        row["errors"].append(int(10000*error)+1)
        row["bounds"].append([v2,v1,v0,c0-width,c0+width])
        if not (-32768<=A<32768 and max(v2,v1,v0,term)<S and 0<c0-width<c0+width<U):
            why="width"
        elif error>=8:
            why="precision"
        else:
            why="live"
        row["status"].append(why)
        cell=(c0,L,C) if compact else (base,c0,L,C)
        choices.append(cell if why=="live" else (0,)*len(cell))
    return row,choices


def build():
    par=parent()
    common=par.helper("scaled-carry/seams.py")
    engine=common.helper("astra-front/audit.py")
    polys=[list(common.derivs(g)) for g in range(5)]
    proof=[]
    tables=[[None]*768,[None]*640]
    for f in range(3):
        for sign in (0,1):
            for j in range(128):
                row,cells=cell(f,sign,j,par,engine,polys)
                for t,i,c in zip(tables,row["index"],cells):
                    assert t[i] in (None,c)
                    t[i]=c
                proof.append(row)
    return proof,tables


def render(seq,k):
    unit=("<IIii","<Iii")[k]
    buf=b"".join(struct.pack(unit,*row) for row in seq)
    body=f"static const struct {MODES[k]} r{k}[{len(seq)}] = {{\n"
    for row in seq:
        body+="  {"+",".join(str(v)+("u" if j<2-k else "") for j,v in enumerate(row))+"},\n"
    return buf,(body+"};\n").encode("ascii")


if __name__=="__main__":
    proof,tables=build()
    outputs={}
    for k,seq in enumerate(tables):
        binary,src=render(seq,k)
        for suffix,b in ((".bin",binary),(".inc",src)):
            name=MODES[k]+suffix
            (HERE/name).write_bytes(b)
            outputs[name]=digest(b)
    summary=[]
    for k in (0,1):
        tally=Counter(r["status"][k] for r in proof)
        active=[r for r in proof if r["status"][k]=="live"]
        summary.append({"count":dict(tally),"error_1e4":max(r["errors"][k] for r in active),
                        "max_intermediate":max(max(r["bounds"][k][:3]) for r in active)})
    save("design.json",{"parent":sha(HERE.parent/"payload-base/SHA256SUMS"),"driver":sha("models.py"),
                        "plan":sha("PLAN.md"),"files":outputs,"summary":summary,"rows":proof})
    print(summary)
