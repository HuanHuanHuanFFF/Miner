"""Check actual C ingress/index observations on the repaired sources, not their parents."""

import json
import os
import tempfile
from pathlib import Path

from build import HERE, json_write, sub, sha
from check import FLAGS, HEADER, HEADER_SHA, invoke, source_paths
from prove import FRAC, direct_kfn, ror9, rows, ta_index, u32

NAMES = ("exp", "sigmoid", "tanh")
EVENT = ("none", "rv_deep", "rv_tanh", "rv_scella", "thumb_deep", "thumb_exp_neg", "thumb_exp_pos", "rv_kr")
TRAILER = """
#include <stddef.h>
_Static_assert(sizeof(struct t_ep) == 16 && _Alignof(struct t_ep) == 4 && offsetof(struct t_ep, t_q) == 0 &&
               offsetof(struct t_ep, t_v) == 4 && offsetof(struct t_ep, t_p) == 8 &&
               offsetof(struct t_ep, t_aux) == 12, "old Thumb byte layout");
_Static_assert(sizeof(struct t_cbank) == 12 && sizeof(struct rl_r) == 16 &&
               sizeof(struct rx_r) == 16 && sizeof(ex8_r) == 1596 &&
               _Alignof(struct t_cbank) == 4 && _Alignof(struct rl_r) == 4 &&
               _Alignof(struct rx_r) == 4, "old table strides and alignment");
"""


def instrument(s):
    s = ("void repair_index(unsigned, uint32_t, uint32_t);\n" + s + TRAILER)
    edits = (
        ("const uint32_t *b = ex8_r.row + (2u * sn - 15u);", "1u, sn, 2u * sn - 15u"),
        ("uint32_t j = (o_ >> 4) + 1u - 0x2000u;\n    const struct rx_r *q = &ta_r[j];", None),
        ("uint32_t j = (o_ >> 4) + 1u - 0x2040u;\n    const struct rx_r *q = &ta_r[j];", None),
        ("uint32_t t_T = t_eps[t_dk & 511u].t_aux;", "4u, t_dk, t_dk & 511u"),
    )
    for i, (anchor, args) in enumerate(edits, 1):
        if args is None:
            head, load = anchor.split("\n    ")
            args = "2u, k_, j" if i == 2 else "3u, o_, j"
            s = sub(s, anchor, f"{head}\n    repair_index({args});\n    {load}")
        else:
            s = sub(s, anchor, f"repair_index({args});\n    {anchor}")
    s = sub(s, "      V = rt_cell_r(r, t, (int32_t) th_);",
            "      repair_index(7u, V, (uint32_t) (r - kr_r));\n      V = rt_cell_r(r, t, (int32_t) th_);")
    expr = "uint32_t t_T = t_eps[t_kb >> 23].t_aux;"
    a, b, c = s.split(expr)
    return a + "repair_index(5u, t_kb, t_kb >> 23);\n      " + expr + b + \
        "repair_index(6u, t_kb, t_kb >> 23);\n      " + expr + c


def cases(sel, cfg, facts):
    if sel == 1:
        for item in facts["rv"]["deep_sigmoid_bins"]:
            for w in sorted({int(item[k], 16) for k in ("lo", "hi")}):
                yield (1, w, 1, item["sn"], item["row_reads"][0])
        for w in (0x400000ba, 0xc00000ba):
            yield (2, w, 2, 0x449b0180, 1)
        w = int(facts["rv"]["witnesses"]["scella"]["w"], 16)
        o = (((w << 1) >> 14) + 16) & ~31
        yield (1, w, 3, o, ta_index(w << 1, 0x2040))
        kr = facts["rv"]["witnesses"]["tanh_kr"]
        yield (2, int(kr["w"], 16), 7, int(kr["V"], 16), kr["row_after_increment_test"])
    else:
        yield (1, 0xc1000000, 4, 0xe4ea, 234)
        bank = rows(cfg, "t_xrow")
        for route in facts["thumb"]["exp_routes"]:
            sign, s = route["sign"], route["s"]
            lo, hi = [int(route[k], 16) for k in ("lo", "hi")]
            for w in sorted({lo, lo + 1, (lo + hi) // 2, hi - 1, hi}):
                if s < 12:
                    C, _, _, B, B2, _, _ = bank[s]
                    X = (B + C * (w >> 9)) if sign else (B2 - C * (w >> 9))
                    kb = ror9(u32(X) >> 15)
                else:
                    kfn = direct_kfn(sign, s, (w & FRAC) >> 6)
                    kb = ror9(0x8000fbff - kfn if sign else 0x2000fc00 + kfn)
                yield (0, w, 5 if sign else 6, kb, kb >> 23)
        for w in (0xc2aeac40, 0xc2aeac52, 0xc2aeac53, 0x42b17216, 0x42b17217, 0x42b17218):
            yield (0, w, 0, 0, 0)


def driver(cases):
    table = "".join("    {" + ", ".join(f"0x{x:x}u" for x in c) + "},\n" for c in cases)
    return """#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
uint32_t eik_exp(uint32_t), eik_sigmoid(uint32_t), eik_tanh(uint32_t);
static uint32_t (*const fn[])(uint32_t) = {eik_exp, eik_sigmoid, eik_tanh};
static const struct row {uint32_t fn, w, event, a, b;} tests[] = {
""" + table + """};
static uint32_t seen, ra, rb;
void repair_index(unsigned event, uint32_t a, uint32_t b)
{
    if (seen != 0u) abort();
    seen = event;
    ra = a;
    rb = b;
}
int main(void)
{
    for (unsigned i = 0; i < sizeof tests / sizeof tests[0]; ++i) {
        const struct row *r = &tests[i];
        seen = ra = rb = 0u;
        uint32_t out = fn[r->fn](r->w);
        if (seen != r->event || ra != r->a || rb != r->b) {
            fprintf(stderr, "%08x: event/a/b %u/%08x/%u wanted %u/%08x/%u\\n",
                    r->w, seen, ra, rb, r->event, r->a, r->b);
            return 1;
        }
        printf("%u %08x %u %08x %u %08x\\n", r->fn, r->w, seen, ra, rb, out);
    }
    return 0;
}
"""


def main():
    refs = source_paths()
    refs.pop("base")
    facts = json.loads((HERE / "indices.json").read_bytes())
    hashes = {k: sha(p.read_bytes()) for k, p in refs.items()}
    assert hashes == facts["sources_sha256"]
    cc = os.environ.get("CC", "gcc")
    observed = {}
    with tempfile.TemporaryDirectory(dir=HERE, prefix="witness-work-") as tmp:
        work = Path(tmp)
        for sel in (0, 1):
            harness = work / "driver.c"
            harness.write_bytes(driver(cases(sel, refs["cfg"].read_text(encoding="ascii"), facts)).encode("ascii"))
            results = {}
            for label, raw in refs.items():
                src, obj, exe = [work / x for x in ("instrumented.c", "probe.o", "probe.exe")]
                src.write_bytes(instrument(raw.read_text(encoding="ascii")).encode("ascii"))
                invoke([cc, *FLAGS, f"-DEIK_SEL={sel}", "-include", HEADER, "-c", src, "-o", obj], work)
                invoke([cc, *FLAGS, harness, obj, "-o", exe], work)
                results[label] = invoke([exe], work, capture=True).decode("ascii").splitlines()
            assert results["base_fixed"] == results["cfg"] == results["prune"]
            case_rows = []
            for line in results["cfg"]:
                f, w, event, a, b, out = line.split()
                case_rows.append({"function": NAMES[int(f)], "word": "0x" + w, "event": EVENT[int(event)],
                                  "state": "0x" + a, "index": int(b), "output": "0x" + out})
            observed[sel] = case_rows
    json_write("witness.json", {"sources_sha256": hashes, "header_sha256": HEADER_SHA,
                                "flags": FLAGS, "selectors": observed,
                                "scope": "Selected words, all three repaired sources independently instrumented."})
    print("Directed C ingress/index observations:", {k: len(v) for k, v in observed.items()})


if __name__ == "__main__":
    main()
