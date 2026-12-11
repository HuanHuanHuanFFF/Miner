"""Read-only binding of archived prices, binary tables and diagnostic results."""
from collections import Counter
from hashlib import sha256
import gzip
import json
import re
import struct

from target import HERE, ARCH, FN, LO, SIGN, sha, tools, module
from cost import load, run


def verify():
    data, words, _, _ = load()
    parsed = lambda n: json.loads((HERE/(n+".json")).read_bytes())
    host, design = parsed("check"), parsed("design")
    # path_ranges are tuples in memory and arrays in the wire format.
    assert json.loads(json.dumps(run())) == parsed("cost")
    assert all(sha(n) == v for n,v in host["sources"].items())
    assert sha("host.jsonl.gz") == host["grid_trace_sha256"]
    raw = gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert sha256(raw).hexdigest() == host["grid_plain_sha256"]
    seen = set()
    for f,w,y,k in map(json.loads,raw.splitlines()):
        key = f,int(w,16)
        assert key not in seen
        seen.add(key)
        assert words[key][:5] == [f,w,True,k,y]
    assert len(seen) == data["dev_rows"] == host["grid_words"]
    assert {k for k,v in words.items() if v[2]} == seen
    tab = (HERE/"rows.bin").read_bytes()
    entries = re.findall(r"\{([-\d, ]+)\}",(HERE/"bank.inc").read_text(encoding="ascii"))
    assert len(entries) == 640
    assert b"".join(struct.pack("<Iiihh" if i < 320 else "<hhhH", *map(int,s.split(",")))
                    for i,s in enumerate(entries)) == tab
    terminal = set()
    for j,r in enumerate(design["rows"]):
        g,i = divmod(j,64)
        m, = struct.unpack_from("<H",tab,5120+8*j+6)
        for k,z,side,y in r["terminal"]:
            assert -64 <= z < 64 and (m*(2*k+1) >> 15) % 2 == side
            for s in ((0,SIGN) if g == 4 else ((g%2)*SIGN,)):
                key = FN[g//2],s+LO+(i << 16)+k
                assert words[key][3:5] == [3,f"{int(y,16)|(s if g==4 else 0):08x}"]
                terminal.add(key)
    assert terminal == {k for k,t in words.items() if t[3] == 3}
    t,isa,helpers = tools()
    assert data["helper_sources"] == helpers
    replayed = 0
    for ia,arch in enumerate(ARCH):
        call = getattr(isa,t.ARCH[arch][3])
        for mode in (1,2,3):
            saved = data["targets"][arch]["depth"][str(mode)]
            assert sha256(module(mode).encode("ascii")).hexdigest() == saved["ir_sha256"]
            obj = (HERE/f"depth{mode}-{arch}.elf").read_bytes()
            entries = {}
            for name in FN:
                pc,maps,sz,rel = isa.image(obj,"jet_"+name)
                assert sz == saved["sections"]
                assert {str(k):v for k,v in rel.items()} == saved["relocations"]
                assert tab[:5120] in b"".join(maps.values())
                if mode > 1:
                    assert tab[5120:] in b"".join(maps.values())
                entries[name] = pc,maps
            for (f,w),row in words.items():
                y = int(row[4],16) if 0 < row[3] <= mode else 0
                assert call(*entries[f],w) == (y,row[4+4*ia+mode])
                replayed += 1
    return {"matched_words":len(words),"replays":replayed,"complete_last_stage":len(terminal),
            "levels":dict(Counter(t[3] for t in words.values()))}


if __name__ == "__main__":
    print(verify())
