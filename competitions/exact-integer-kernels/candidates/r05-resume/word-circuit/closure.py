"""Illustrate all-word closure with the unmodified exact-c fallback (not a speed candidate)."""

from contextlib import ExitStack
import json

from host import native, work_area
from research import HERE, H, generate, c_func, read_ref, sha
from synth import generated_c, selected


FUN = ("eik_tanh", "eik_sigmoid", "eik_exp")


def make_entry():
    _, orig, proof = generate()
    census = json.loads((HERE/"synth-receipt.json").read_text())
    choices = selected(census)
    assert generated_c(choices).encode("ascii") == (HERE/"synthesized.c").read_bytes()
    tan = "wc_tanh_ten_instruction_prefix_first"
    sig = "wc_sigmoid_unsigned"
    code = read_ref("exact-c").read_bytes().decode("utf-8").replace("\r\n", "\n")
    helpers = "\n".join("static "+c_func(name, ast)
                        for name, ast in ((tan, choices[tan]), (sig, orig[sig])))
    anchor = "/* ---- your fast paths ---- */"
    assert code.count(anchor) == 1
    code = code.replace(anchor, anchor+"\n\n"+helpers)
    for f, name in (("tanh", tan), ("sigmoid", sig)):
        stub = f"""static bool fast_{f}(uint32_t x, uint32_t *out)
{{
    (void)x;
    (void)out;
    return false;
}}"""
        change = f"""static bool fast_{f}(uint32_t x, uint32_t *out)
{{
    uint32_t y = {name}(x);
    if (y == 0xffffffffu)
        return false;
    *out = y;
    return true;
}}"""
        assert code.count(stub) == 1
        code = code.replace(stub, change)
    base = read_ref("exact-c").read_bytes().decode("utf-8").replace("\r\n", "\n")
    reference_anchor = "/* ---- fallback: the incumbent"
    assert code.split(reference_anchor)[1] == base.split(reference_anchor)[1]
    return code, proof


def smoke_grid(proof):
    mant = (0, 1, 2, H//8, H//4, H//2, 3*H//4, H-2, H-1)
    grid = {(s << 31) | (e*H + j) for s in range(2) for e in range(256) for j in mant}
    for point in [*(int(x, 16) for x in proof["tanh_positive_cuts"]), 0x33800000,
                  0x3a000000, 0x3a800000, 0x42b17218, 0x42cff1b5, 0x42aeac50]:
        for s in range(2):
            for d in (-2, -1, 0, 1, 2):
                grid.add((s << 31) | (point+d))
    return sorted(grid)


def main():
    entry, proof = make_entry()
    p = HERE/"entry-exact-closure.c"
    raw = entry.encode("utf-8")
    assert len(raw) < 256000
    p.write_bytes(raw)
    grid = smoke_grid(proof)
    with work_area() as (work, env), ExitStack() as stack:
        lib = stack.enter_context(native(work, env, "closure", FUN, probe=p))
        test = [(key, selector, stack.enter_context(native(work, env, key, FUN, selector)))
                for key, selector in (("exact-c", None), ("#50", 0), ("#50", 1))]
        for w in grid:
            for f in FUN:
                got = lib[f](w)
                for key, sel, ref in test:
                    expected = ref[f](w)
                    assert got == expected, (key, sel, f, hex(w), hex(got), hex(expected))
    out = {"seed": None, "source_sha256": sha(raw), "source_bytes": len(raw),
           "scope": "only C correctness closure; unchanged exact-c miss/exp paths, never a speed candidate",
           "smoke_words_every_binary32_exponent_and_sign": len(grid),
           "outputs_per_reference": 3*len(grid), "mismatches": 0,
           "unique_added_data_table_bytes": 0, "pinned_target_link_bytes": "UNKNOWN",
           "official_full_gate": "not run"}
    text = json.dumps(out, indent=2)+"\n"
    (HERE/"closure-receipt.json").write_text(text, encoding="ascii", newline="\n")
    print(text, end="")


if __name__ == "__main__":
    main()
