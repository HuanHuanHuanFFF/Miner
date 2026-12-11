"""One proof-driven common sigmoid radius. Keep the first run and non-sigmoid probes intact."""
from collections import Counter
import gzip
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from bank import HERE,sha,dump,stamp,S,M,START
from host import exercise,history,DRIVER
from machine import helper,ir


def main():
    start=stamp()
    old,dev,pins=history()
    meta=json.loads((HERE/"bank.json").read_bytes())
    charts=meta["charts"]
    oldtab=(HERE/"bank.bin").read_bytes()
    assert sha(oldtab)==meta["sha256"]
    assert 4<max(charts[i]["max_error_active"] for i in (2,3))<8
    # Both signs of the same entry use a common immediate 240. Move bias
    # 16 to 8 without changing the approximation of any real number.
    tab=bytearray(oldtab)
    for i in range(2*129,4*129):
        b=struct.unpack_from("<I",tab,8*i+4)[0]
        if b:
            struct.pack_into("<I",tab,8*i+4,b-8)
    table=("static const struct pair bank[645]={\n"+",\n".join(
        "{%d,%du}"%(a,t) for a,t in struct.iter_unpack("<iI",tab))+"};").encode()
    body=(HERE/"core.c").read_bytes().replace(b"p&224u",b"p&((g==2u||g==3u)?240u:224u)")
    assert b"240u" in body
    src=body.replace(b"/* TABLE */",table)+DRIVER
    (HERE/"radius.c").write_bytes(src)
    with TemporaryDirectory(dir=HERE) as tmp:
        rows,hits,cc=exercise(Path(tmp),src,old)
    rows=[r for r in rows if r[0]==1]
    t,isa,helpers=helper()
    summary={}
    mainrec=json.loads((HERE/"target.json").read_bytes())
    oldrows={(f,w):r for f,w,*r in struct.iter_unpack("<9I",gzip.decompress(
             (HERE/"target.u32le.gz").read_bytes()))}
    for tgt in ("rv32im","thumbv6m"):
        evaluate=getattr(isa,t.ARCH[tgt][3])
        for only in (0,1):
            key=tgt+("-negative" if only else "-paired")
            bank=b"".join(tab[i*1032:(i+1)*1032] for i in (1,3,4)) if only else bytes(tab)
            code=ir(tgt,only,bank)
            lo,hi=code.index("@sigmoid_r"),code.index("@tanh_r")
            before=code[lo:hi]
            assert before.count(", 224")==1
            code=code[:lo]+before.replace(", 224",", 240")+code[hi:]
            obj,asm=t.target_obj(isa,code,tgt)
            path=HERE/("radius-"+key+".s")
            path.write_bytes(asm.encode())
            pc,maps,sizes,rel=isa.image(obj,"sigmoid_r")
            assert sizes==mainrec["cases"][key]["sizes"]
            counts=Counter()
            pairs={}
            for r in rows:
                _,w=r[:2]
                y,n=evaluate(pc,maps,w)
                assert y==r[3+only]
                pairs[w]=y,n
                if y>1:
                    counts[n]+=1
                r.append(n)
            fee={}
            ws=old[tgt,"sigmoid"]
            for sign in ((S,) if only else (0,S)):
                words=[w for w in ws if START+sign<=w<START+sign+M]
                good=[w for w in words if pairs[w][0]>1]
                fee["-" if sign else "+"]={
                    "hits":len(good),"cheaper":sum(pairs[w][1]<ws[w][0] for w in good),
                    "old_total":sum(ws[w][0] for w in words),
                    "new_total":sum(pairs[w][1]+(ws[w][0] if pairs[w][0]<2 else 0) for w in words)}
            summary[key]={"sizes":sizes,"counts":counts,"fees":fee,"ir":sha(code.encode()),
                          "asm":sha(path.read_bytes()),"elf":sha(obj)}
            print(key,counts,fee)
    traced=gzip.compress(b"".join(struct.pack("<9I",*r) for r in rows),mtime=0)
    (HERE/"radius.u32le.gz").write_bytes(traced)
    new={r[1]:r for r in rows}
    # Replace only sigmoid, retaining the exact previous two function traces.
    ratios={}
    first=json.loads((HERE/"price.json").read_bytes())
    for only,name in enumerate(("paired","negative")):
        rel=1.
        for t in dev.TGT:
            col=mainrec["columns"].index(t+"-"+name)
            ws=old[t,"sigmoid"]
            for g,weight in enumerate(dev.W):
                prev=sum((oldrows[1,w][col-2]+(c if oldrows[1,w][1+only]<2 else 0))*p[g]
                         for w,(c,p) in ws.items())
                changed=sum((new[w][col]+(c if new[w][3+only]<2 else 0))*p[g]
                             for w,(c,p) in ws.items())
                rel*=(changed/prev)**(weight/6)
        ratios[name]={k:first["summary"][name][k]*rel for k in ("time","all_8KiB","stacked")}
    dump("radius.json",{"start":start,"finish":stamp(),"scope":"Only sigmoid now uses 8 ticks; same "
          "table size, same history, same compiler, same other two functions. No Hard/score inputs.",
          "inputs":{p:sha((HERE/p).read_bytes()) for p in ("radius.py","machine.py","host.py","bank.bin",
                    "price.json","target.u32le.gz","radius.c","radius.u32le.gz")},
          "helper":helpers,"dev":pins,**cc,"sigmoid_grid":len(rows),"sigmoid_target_calls":len(rows)*4,
          "full_hits":hits,"cases":summary,"ratio":ratios})
    print(hits,ratios)


if __name__=="__main__":
    main()
