"""Reconstruct the exact measured C/IR bytes from the frozen compressed bank."""

import gzip
import json
import sys

from check import rows_and_graph
from synth import HERE, decoder, sha


def rebuild():
    synth = json.loads((HERE/"synth.json").read_bytes())
    check = json.loads((HERE/"check.json").read_bytes())
    assert sha((HERE/"synth.json").read_bytes()) == check["synth_sha256"]
    snap = synth["measured_bank"]
    gz = (HERE/"bank.bin.gz").read_bytes()
    assert sha(gz) == check["host"]["bank_bin_gzip_sha256"]
    data = gzip.decompress(gz)
    assert sha(data) == snap["bank_le_u32_sha256"]
    triples, graph = rows_and_graph(data,snap)
    # The decoder uses the packed anchor/slope/root only. Position/lane
    # are validated by rows_and_graph, not read at target runtime.
    meta = [(None,None,*v) for v in triples]
    ans = {}
    for mode, name in (("c","probe.c"),("ir","probe.ll")):
        b = decoder(graph,meta,snap,mode).encode("ascii")
        assert sha(b) == snap[f"probe_{mode}_sha256"]
        ans[name] = b
    return {"bank.bin":data, **ans}


def main():
    assert sys.argv[1:] in ([],["--write"])
    for n,b in rebuild().items():
        if sys.argv[1:]:
            p = HERE/n
            if p.exists():
                assert p.read_bytes()==b, n
            else:
                p.write_bytes(b)
        print(n,len(b),sha(b))


if __name__=="__main__":
    main()
