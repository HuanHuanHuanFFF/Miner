"""Supplemental exactly-pinned wrap, low-phase parity, and RV layout checks."""

from pathlib import Path
from tempfile import TemporaryDirectory
import ctypes as ct
import json
import os

import screen as s


def wrap():
    a,w,b,h=0x13581357,0xc04042ff,0x7ff04d03,0x41000000
    tab=[((j**3+17*j+31)%s.BYTE)-128 for j in range(s.BYTE)]
    rot=[]
    y=[]
    ps=[]
    for i in range(4):
        v=w+i*s.STEP
        p=(a*v+b)&s.MASK
        c=p>>s.SHIFT
        j=(p^c^(v >> 18))&255
        ps.append(p)
        rot.append(j)
        y.append((h+c+tab[j])&s.MASK)
    step=(a*s.STEP)&s.MASK
    drops=[i for i in range(3) if ps[i]+step> s.MASK]
    assert step and drops==[1] and ps[1]>ps[2]
    assert all(ps[i+1]==(ps[i]+step)&s.MASK for i in range(3))
    assert rot==[67,66,65,64] and s.rect(y)==18 and s.profile(y)==s.profile(tab[64:68])==(28,196,18)
    return {"p":[s.hx(x) for x in ps],"real_wrap_after_slot":drops[0],
            "origin":s.hx(w),"B":s.hx(b),"indices":rot,"rectangle":18,"profile":[28,196,18]}


def extra_veto(rows):
    for n,h in s.REF.items():
        assert s.digest((s.RT/n).read_bytes())==h
    vt,seen={},0
    width=s.ROW//2048
    assert width==512
    with TemporaryDirectory(dir=s.RT.parent,prefix="circuit-parity-") as name:
        p=Path(name)
        out=p/("ref.dll" if os.name=="nt" else "ref.so")
        env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),name)
        cc=os.environ.get("CC","gcc")
        s.sp.run([cc,"-std=c11","-O2","-ffreestanding","-fno-builtin",
                  "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-shared",
                  *(["-static-libgcc"] if os.name=="nt" else ["-fPIC"]),
                  "-include",str(s.RT/"eik.h"),str(s.RT/"template.c"),"-o",str(out)],
                 check=True,cwd=name,env=env,timeout=40)
        lib=ct.CDLL(str(out))
        try:
            ref={k:getattr(lib,"eik_"+k) for k in s.FN}
            for f in ref.values():
                f.argtypes=[ct.c_uint32]; f.restype=ct.c_uint32
            for (f,row),r in rows.items():
                if r["decision"]!="not_vetoed":
                    continue
                base=row+1024
                ws=[base+2048*i for i in range(width)]
                y=list(map(ref[f],ws)); seen+=len(y)
                candidates={e%s.MOD for e in range(y[1]-y[0]-255,y[1]-y[0]+256) if e%2==0}
                assert candidates
                indices=[0,1]
                for i in (width-1,*range(2,width-1)):
                    new={x for x in candidates if abs(((i*x+y[0]-y[i]+s.MOD//2)%s.MOD)-s.MOD//2)<=255}
                    if new!=candidates:
                        indices.append(i)
                    candidates=new
                    if not candidates:
                        vt[f,row]={"indices":indices,"words":[s.hx(ws[j]) for j in indices],
                                   "outputs":[s.hx(y[j]) for j in indices]}
                        break
        finally:
            (s._ctypes.FreeLibrary if os.name=="nt" else s._ctypes.dlclose)(lib._handle)
    assert seen==82*width
    assert len(vt)==13 and vt["exp",0x3d200000]["indices"]==[0,1,511],len(vt)
    return vt,seen


def layout():
    # Banks first, then three RV function pairs of exactly 176 B. Split
    # each bank reference into AUIPC and imm12 folded into both loads + LB.
    rows=[]
    for i in range(6):
        f,k=divmod(i,2)
        auipc=s.TABLE+176*f+24+84*k
        distance=832*i-auipc
        first=(distance+2048)//4096
        low=distance-first*4096
        assert all(-2048<=x<2048 for x in (low,low+4,low+576))
        rows.append([auipc,first,low,low+4,low+576])
    return rows


def main():
    p=s.HERE/"result.json"
    data=json.loads(p.read_bytes())
    assert data["script_sha256"]==s.digest((s.HERE/"screen.py").read_bytes())
    old,tr=s.old_development()
    r,dev,_,words,n,pairs,comp=s.native_scan(old)
    assert tr==data["dev_provenance"]["trace_sha256"] and words==data["natural_reference"]["packed_stream_sha256"]
    assert n==235008 and pairs==6912
    assert {f+"/"+s.hx(a):v for (f,a),v in r.items()}==data["rows"]
    ext,k=extra_veto(r)
    rr={k:{"decision":"even_step_veto"} if k in ext else v for k,v in r.items()}
    reprice={"old_pricing_and_new_vetoes":s.budget(old,rr,dev)["scenarios"]}
    ld=layout()
    s.TEXT["rv32im"]=528
    s.FEE["rv32im"]=(22,11,6)
    reprice.update(new_layout_old_vetoes=s.budget(old,r,dev)["scenarios"],
                   new_layout_and_new_vetoes=s.budget(old,rr,dev)["scenarios"])
    v={"driver_sha256":s.digest(Path(__file__).read_bytes()),"result_sha256":s.digest(p.read_bytes()),
       "authentic_wrap":wrap(),"additional_reference_calls":k,
       "additional_vetoes":{f+"/"+s.hx(a):v for (f,a),v in ext.items()},"remaining_not_vetoed":69,
       "rv_layout_cols":["auipc_pc_relative_banks","hi_pages","H_imm12","A_imm12","D_imm12"],
       "rv_layout":ld,"new_fee_rv_hit_row_off":[22,11,6],"rv_text_plus_table_bytes":5520,
       "scenario_replays":reprice,
       "scope":"No new emitted circuit; exact-c reference comparisons and revised optimistic layout accounting only."}
    (s.HERE/"review.json").write_bytes((json.dumps(v,indent=2)+"\n").encode("ascii"))
    print("PASS",len(ext),"additional even-step vetoes",reprice)


if __name__=="__main__":
    main()
