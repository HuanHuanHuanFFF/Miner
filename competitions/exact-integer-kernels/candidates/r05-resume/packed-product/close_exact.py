"""Compose the guarded phase-b11 core with the pinned exact-c entry.

This is a correctness-closure recipe, not a candidate for the score target:
on every MISS it intentionally uses the slow exact-c path.
"""
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

from generate import DIR

ROOT = DIR.parents[4]
RUNTIME = ROOT / ".runtime/eik-r01"
PIN = "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
HDR = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
MARK = b"""static bool fast_exp(uint32_t x, uint32_t *out)
{
    (void)x;
    (void)out;
    return false;
}"""
GLUE = b"""static bool fast_exp(uint32_t x, uint32_t *out)
{
    *out = pp_negexp(x);
    return *out != 0u;
}"""
SMOKE = r"""
#include <stdint.h>
#include <stdio.h>

#define TEST(name) \
    uint32_t eik_##name(uint32_t w); \
    uint32_t ref_##name(uint32_t w)
TEST(exp); TEST(sigmoid); TEST(tanh);

int main(void)
{
    for (uint32_t i = 0; i < 4096u + 2048u; ++i) {
        uint32_t w = i < 4096u ? (i << 20) | ((i * 509u) & 0xfffffu) :
                                0xbf800000u + ((i - 4096u) << 12);
        if (eik_exp(w) != ref_exp(w) || eik_sigmoid(w) != ref_sigmoid(w) ||
            eik_tanh(w) != ref_tanh(w)) {
            fprintf(stderr, "composition mismatch: %08x\n", w);
            return 1;
        }
    }
    return 0;
}
"""


def sha(x):
    return hashlib.sha256(x).hexdigest()


def main():
    ref = RUNTIME / "template.c"
    hdr = RUNTIME / "eik.h"
    p = DIR / "phase-b11.c"
    c, t = p.read_bytes(), ref.read_bytes()
    assert sha(hdr.read_bytes()) == HDR
    assert sha(t) == PIN
    assert sha(c) == json.loads(p.with_suffix(".json").read_text())["sha256"]
    assert t.count(MARK) == c.count(b"uint32_t eik_exp(") == 1
    standalone = t.replace(MARK, c.replace(b"uint32_t eik_exp(", b"static uint32_t pp_negexp(")
                          + b"\n" + GLUE)
    assert len(standalone) < 262144
    merged = DIR / "entry-exact-closure.c"
    merged.write_bytes(standalone)

    cc = os.environ.get("CC", "gcc")
    src_flags = ["-std=c11", "-O2", "-ftrapv", "-include", str(hdr)]
    with tempfile.TemporaryDirectory(dir=DIR, prefix="closure-") as work:
        tmp = Path(work)
        env = os.environ | {"TEMP": work, "TMP": work, "TMPDIR": work}
        ren = [f"-Deik_{fn}=ref_{fn}" for fn in ("sigmoid", "tanh", "exp")]
        driver = tmp / "smoke.c"
        driver.write_bytes(SMOKE.encode("ascii"))
        exe = tmp / ("smoke.exe" if os.name == "nt" else "smoke")

        def run(*args):
            subprocess.run([str(x) for x in args], cwd=DIR, env=env, check=True, timeout=30)

        run(cc, *src_flags, *ren, "-c", ref, "-o", tmp / "ref.o")
        run(cc, *src_flags, "-c", merged, "-o", tmp / "closure.o")
        run(cc, "-O2", "-ftrapv", driver, tmp / "ref.o", tmp / "closure.o", "-o", exe)
        run(exe)

    data = {
        "source": merged.name, "bytes": len(standalone), "sha256": sha(standalone),
        "probe_sha256": sha(c), "template_sha256": PIN, "header_sha256": HDR,
        "native_comparison_words": 6144, "native_comparisons": 6144 * 3,
        "differences": 0,
        "scope": "correctness composition only, no official fullcheck or target score",
    }
    text = json.dumps(data, indent=2) + "\n"
    merged.with_suffix(".json").write_bytes(text.encode("ascii"))
    print(text, end="")


if __name__ == "__main__":
    main()
