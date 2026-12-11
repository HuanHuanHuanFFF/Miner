"""Fill the missing output seams and replay the archived ELF without refitting."""
from collections import Counter
import gzip
import json
from target import binding
from test import native, FN, ISA, util
from cost import compute
from design import HERE, N, S, LO, dig, sha, save


def run():
    q = HERE.parent/"astra-front/audit.py"
    assert sha(q) == "15d1f3f9ae1c987d602d2b617cc7e02619e81d78474d385220228fa9cd406779"
    spec = util.spec_from_file_location("proof",q)
    audit = util.module_from_spec(spec)
    spec.loader.exec_module(audit)
    h,isa,_ = binding()
    costs = compute()
    assert json.loads(json.dumps(costs)) == json.loads((HERE/"cost.json").read_bytes())
    doc = json.loads((HERE/"target.json").read_bytes())
    raw = gzip.decompress((HERE/"probe.jsonl.gz").read_bytes())
    stored = list(map(json.loads,raw.splitlines()))
    assert len(stored)==doc["rows"] and doc["plain"]==dig(raw)
    present = {(f,w) for f,w,*_ in stored}
    extra = []
    cuts = []
    unguarded = []
    with native() as (lib,src):
        host = json.loads((HERE/"host.json").read_bytes())
        assert src==host["compiled"]
        for f in (1,2):
            ref = getattr(lib,"eik_"+FN[f])
            for sign in (0,S):
                start = sign+LO
                end = start+(7 if f==2 else 8)*N-1
                exponent = lambda w:(ref(w)>>23)&255
                first,last = exponent(start),exponent(end)
                for e in range(min(first,last)+1,max(first,last)+1):
                    a,b = start,end
                    while a+1 < b:
                        mid = (a+b)//2
                        if (exponent(mid)<e)==(first<last):
                            a = mid
                        else:
                            b = mid
                    assert {exponent(a),exponent(b)} == {e-1,e}
                    cuts.append([f,b,e-127])
                    for w in range(b-3,b+4):
                        truth = ref(w)
                        vals = [lib.fused(w,f,i) for i in (1,2,3,4)]
                        assert lib.closed(w,f) == truth and vals[2] in (truth,0)
                        extra.append([f,w,(f,w) in present,truth,*vals])
        for f,w,_,kind,y,p,v,b,g,*_ in stored:
            if kind=="outside":
                continue
            audit.verify(FN[f],w,y)
            if g and g!=y:
                unguarded.append([FN[f],f"{w:08x}",f"{g:08x}",f"{y:08x}"])
    for f,w,_,y,*_ in extra:
        audit.verify(FN[f],w,y)
    assert len(cuts)==20 and len(extra)==140 and len(unguarded)==14
    checks = {}
    for i,arch in enumerate(ISA):
        run_elf = getattr(isa,h.ARCH[arch][3])
        for stage in (1,2,3):
            key = f"{arch}-{stage}"
            obj = (HERE/f"stage-{key}.elf").read_bytes()
            entries = [isa.image(obj,name+"_p")[:2] for name in FN]
            for row in stored:
                assert run_elf(*entries[row[0]],(row[1],0)) == (row[4+stage],row[8+3*i+stage])
            cc = Counter()
            for row in extra:
                v,n = run_elf(*entries[row[0]],(row[1],0))
                assert v == row[3+stage]
                row.append(n)
                cc[n]+=1
            checks[key] = dict(cc)
    return {"driver":sha("edge_audit.py"),"interval":sha(q),
            "receipts":{n:sha(n+".json") for n in ("host","target","cost")},
            "repeated":len(stored)*6,"additional":len(extra)*6,
            "already_in_host_trace":sum(t[2] for t in extra),
            "old_unguarded_errors":unguarded,"cuts":cuts,"extra_prices":checks,
            "extra_accepted":sum(bool(r[6]) for r in extra),
            "columns":"fn w present truth p v accepted unguarded rv1 rv2 rv3 m01 m02 m03","extra":extra}


if __name__ == "__main__":
    out = run()
    save("edge_audit.json",out)
    print(len(out["cuts"]),len(out["extra"]),out["already_in_host_trace"],out["extra_accepted"])
