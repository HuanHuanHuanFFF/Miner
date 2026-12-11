"""Static path prices on the seedless public development grid. No score files."""
import gzip
import json
import math
import struct
from zipfile import ZipFile

from probe import (HERE, FN, G, PAIRS, LO, HI, ROW, FREEZE, RES,
                   graph_of, digest, save, independent)


ARCHIVE = HERE.parents[1] / "r05-resume/measurement/artifact-48755072668.zip"
TRACE = "fb1f8c067fe333b8491d405648b77730a0cd67fd5aaa52cfb9fd280520654b3d"
SRC = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
ISA = ("rv32im", "thumbv6m")
BASE = (18960, 20500)
FRONT = (6912+600, 6912+396)
SCHEDULE = ((25, 16, 6), (30, 23, 8))
WEIGHTS = (.55, .30, .05)
MODES = ("unconstrained", "mask", "arbitrary_cells")


def mass(f, word, split=1, part=0):
    e = (word >> 23) & 255
    n = (64 if 96 <= e <= 134 else 4) * split
    i = ((word & 0x7fffff)//((1 << 23)//(n//split))) * split + part
    typ = 0.
    if e not in (0, 255):
        a, b = math.ldexp(1+i/n, e-127), math.ldexp(1+(i+1)/n, e-127)

        def normal(sd):
            return math.erfc(a/(sd*math.sqrt(2)))-math.erfc(b/(sd*math.sqrt(2)))
        typ = ((.9 if word >> 31 else .1)*normal(3) if f == "exp"
               else .5*(.8*normal(3)+.2*normal(1)))
    return typ, 1/(78*n) if 96 <= e <= 134 else 0., 1/(512*n)


def dev():
    with ZipFile(ARCHIVE) as z:
        doc = json.loads(z.read("r05-public-portfolio.json"))
        raw = z.read("r05-public-portfolio.jsonl.gz")
    assert doc["scope"] == ("custom diagnostic only; no score corpus, hard or seed; "
                            "optimistic score proxy hard 1, size 0")
    assert doc["source_sha256"]["50"] == SRC and doc["raw_sha256"] == TRACE == digest(raw)
    data = {(isa, fn): {} for isa in ISA for fn in FN}
    for line in gzip.decompress(raw).splitlines():
        isa, f, h, _, prices = json.loads(line)
        w = int(h, 16)
        assert w not in data[isa, f]
        data[isa, f][w] = prices["50"], mass(f, w)
    for (isa, f), rows in data.items():
        assert len(rows) == 6728
        control = doc["targets"][isa]["lanes"][f]["per_source"]["50"]
        for g in range(3):
            assert abs(math.fsum(p[g] for c, p in rows.values())-1) < 1e-12
            assert abs(math.fsum(c*p[g] for c, p in rows.values())-control[g]) < 1e-10
    return data


def graphs():
    proof = json.loads((HERE/"screen.json").read_bytes())
    assert proof["freeze_sha256"] == FREEZE == digest((HERE/"FREEZE.md").read_bytes())
    raw = gzip.decompress((HERE/"ranks.u32le.gz").read_bytes())
    assert digest(raw) == proof["plain_sha256"]
    out = {}
    for n, rec in enumerate(proof["rows"]):
        y = struct.unpack_from("<512I", raw, 2048*n)
        relaxed = []
        for k in range(4):
            edges = 0
            for i, (q0, q1) in enumerate(PAIRS):
                for j in range(k*128, k*128+64, 16):
                    diff = y[j+q0]+y[j+64+q0]-y[j+q1]-y[j+64+q1]
                    if diff % 256 not in (0, 1, 255):
                        edges |= 1 << i
                        break
            bits = (int(rec["independent_cells"], 16) >> (16*k)) & 65535
            relaxed.append((graph_of(edges), bits))
        graph, bits = graph_of(int(rec["edge_mask"], 16)), int(rec["live"], 16)
        out[rec["fn"], int(rec["base"], 16)] = {
            "unconstrained": [((0,)*16, 65535)], "mask": [(graph, bits)],
            "arbitrary_cells": relaxed}
    return out


def mwis(graph, bits, value):
    """Maximum weight independent set on <=16 vertices; disabling is allowed."""
    if not bits:
        return 0.
    v = bits.bit_length()-1
    rest = bits ^ (1 << v)
    if value[v] <= 0:
        return mwis(graph, rest, value)
    with_v = value[v]+mwis(graph, rest & ~graph[v], value)
    if not graph[v] & rest:
        return with_v
    return max(with_v, mwis(graph, rest, value))


def group(f, rows, g, integrate):
    """One measured cost per stratum, split by raw q and square label if requested."""
    old = math.fsum(p[g]*c for c, p in rows.values())
    outside = 0.
    groups = {}
    for w, (c, p) in rows.items():
        if not LO <= (w & 0x7fffffff) < HI:
            outside += p[g]
            continue
        b = w & -ROW
        entries = groups.setdefault(b, [])
        q = (w >> 16) & 15
        if integrate:
            for t in range(2):
                # Normal density integrated over one slab of 2^16 raw words.
                # Each square residue has exact uniform mass 1/4 in a slab.
                m = mass(f, w, 2, t)[g]/4
                entries.extend((k, (q & 14)+t, c, m) for k in range(4))
        else:
            entries.append((RES.index((w*w) & 15), q, c, p[g]))
    assert len(groups) == 144
    assert abs(outside+math.fsum(v[3] for row in groups.values() for v in row)-1) < 1e-11
    return old, outside, groups


def lane(f, grouped, mode, price, caps):
    old, outside, groups = grouped
    hit, miss, other = price
    changed = old + outside*other + (1-outside)*miss
    bound = 0.
    for b, row in groups.items():
        charts = caps[f, b][mode]
        weights = [[0.]*16 for chart in charts]
        masses = [[0.]*16 for chart in charts]
        for k, q, cost, p in row:
            i, v = (k, q) if mode == "arbitrary_cells" else (0, q ^ RES[k])
            weights[i][v] += (cost+miss-hit)*p
            masses[i][v] += p
        for i, (graph, bits) in enumerate(charts):
            changed -= mwis(graph, bits, weights[i])
            bound += mwis(graph, bits, masses[i])
    return dict(control=old, changed=changed, possible_mass=bound)


def factor(size):
    return math.prod((65536+a)/(65536+b) for a, b in zip(size, BASE))**.25


def main():
    study, caps = dev(), graphs()
    assert len(caps) == 432
    prices = {"full": SCHEDULE, "free_hit_paid_failures": [(0, a, b) for _, a, b in SCHEDULE]}
    totals = {"front_only": FRONT, "entire_8k": (8192, 8192),
              "retain_50": tuple(a+b for a, b in zip(BASE, FRONT))}
    report = dict(scope="Conditional developer proxy; optimistically choose masks per group and "
                  "ISA. Unresolved words pay same-stratum #50. Hard and tail fixed and cancel.",
                  bound_input_sha256={n: digest((HERE/n).read_bytes())
                                     for n in ("screen.json", "LEDGER.md", "FREEZE.md")},
                  trace_sha256=TRACE, baseline_source_sha256=SRC, baseline_bytes=BASE,
                  schedules_hit_miss_outside=prices, package_bytes=totals,
                  cell_bound_sum=sum(independent(g, b) for r in caps.values()
                                     for g, b in r["arbitrary_cells"]), cases={})
    for split in (True, False):
        grouped = {(t, f, g): group(f, study[t, f], g, split)
                   for t in ISA for f in FN for g in range(3)}
        for mode in MODES:
            for price_name, costs in prices.items():
                tag = ("slabs" if split else "point")+"/"+mode+"/"+price_name
                lanes = {f"{t}/{f}/{g}": lane(f, grouped[t, f, g], mode, costs[i], caps)
                         for i, t in enumerate(ISA) for f in FN for g in range(3)}
                inst = math.exp(math.fsum(WEIGHTS[int(k[-1])]*math.log(r["changed"]/r["control"])
                                         for k, r in lanes.items())/6)
                ratios = {k: inst*factor(v) for k, v in totals.items()}
                report["cases"][tag] = dict(instruction_factor=inst, ratios=ratios, lanes=lanes)
                print(tag, *(round(x, 6) for x in ratios.values()),
                      [round(lanes[f"{ISA[0]}/{f}/0"]["possible_mass"], 6) for f in FN])
    save("budget.json", report)


if __name__ == "__main__":
    main()
