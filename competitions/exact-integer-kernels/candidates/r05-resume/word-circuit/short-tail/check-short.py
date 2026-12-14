"""Compile the typed local rewrite; compare all true callers with exact-c/#50."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import tempfile

from cert import HERE, digest, read_ref, rows, source

CC = os.environ.get("CC", "gcc")
CF = ["-std=c11", "-O2", "-ffreestanding", "-fno-builtin", "-include", str(read_ref("header"))]
TRAP = ["-fsanitize=undefined", "-fsanitize-undefined-trap-on-error"]


@contextmanager
def work_area():
    with tempfile.TemporaryDirectory(prefix=".st-", dir=HERE) as tmp:
        yield Path(tmp), {**os.environ, "TEMP": tmp, "TMP": tmp, "TMPDIR": tmp}


def run(argv, work, env):
    p = subprocess.run(argv, cwd=work, env=env, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"{argv!r}\n{p.stdout}\n{p.stderr}")
    return p.stdout


def rename(prefix):
    return [f"-Deik_{f}={prefix}_{f}" for f in ("tanh", "exp", "sigmoid")]


def marked_parent(src):
    live = "return t_tw_low2(t_w, t_r);"
    dead = "return t_tw_low2(t_t, t_r);"
    assert src.count(live) == src.count(dead) == 1
    return "unsigned long long st_count[2];\n" + src.replace(
        live, "return (++st_count[0], t_tw_low2(t_w, t_r));"
    ).replace(dead, "return (++st_count[1], t_tw_low2(t_t, t_r));")


def typed_experiment(src, rewrite):
    helper = src[src.index("static uint32_t t_pd2("):src.index("inline static uint32_t t_tr(")]
    data = ",\n".join("    {"+", ".join(f"{v}u" for v in row)+"}" for row in rows(src))
    return f"""struct t_ep {{ uint32_t t_q, t_v, t_p, t_aux; }};
{helper}
static const struct t_ep rr[4] = {{
{data}
}};
{rewrite}
uint32_t st_test_y(uint32_t w, unsigned row)
{{
    uint32_t f = w & 0x3fffu;
    uint32_t i = rr[row].t_v + (((rr[row].t_q >> 16) * (f >> 4)) >> 12);
    uint32_t z = rr[row].t_p + (((i >> 6) * f) >> 10);
    uint32_t m = (w & 0x7fffffu) + 0x800000u;
    return ((m << 8) + 200u) - (z >> 6);
}}

uint32_t st_base(uint32_t w, unsigned row)
{{
    uint32_t mu = st_test_y(w,row) >> 7;
    uint32_t m = (w & 0x7fffffu) + 0x800000u;
    uint32_t b = (w & 0xff800000u) - 0x01000000u;
    return t_pd_de2(w, 4u*m + 1u - 2u*mu, b + mu - 1u);
}}

uint32_t st_pure(uint32_t w, unsigned row)
{{
    return st_low2(w, &rr[row]);
}}
"""


def main():
    src = source()
    rew = (HERE/"rewrite.inc").read_bytes()
    with work_area() as (work, env):
        (work/"st-parent.c").write_text(marked_parent(src), encoding="ascii")
        (work/"st-typed.c").write_text(typed_experiment(src, rew.decode("ascii")), encoding="ascii")
        build = [CC, *CF]
        run([*build, "-DEIK_SEL=0", *rename("p50"), "-c", "st-parent.c", "-o", "p.o"], work, env)
        run([*build, *rename("exact"), "-c", str(read_ref("exact-c")), "-o", "e.o"], work, env)
        run([*build, *TRAP, "-static", str(HERE/"check-short.c"), "st-typed.c", "p.o", "e.o",
             "-o", "check.exe"], work, env)
        report = json.loads(run([str(work/"check.exe")], work, env))
        gcc = run([CC, "--version"], work, env).splitlines()[0]
    proof = json.loads((HERE/"cert-receipt.json").read_text())
    assert digest(read_ref("#50").read_bytes()) == proof["parent_sha256"]
    assert sum(report["live_calls_by_exponent"]) == proof["known_call_words_both_signs"]
    assert sum(report["direct_by_exponent"]) == proof["accepted_both_signs"]
    assert sum(report["unresolved_by_exponent"]) == proof["unresolved_both_signs"]
    report.update(seed=None, gcc=gcc, rewrite_sha256=digest(rew),
                  reference_sha256={s:digest(read_ref(s).read_bytes()) for s in ("#50", "exact-c", "header")},
                  flags=CF[:-1]+["eik.h"], candidate_flags=TRAP,
                  scope="instrumented legacy Thumb section counts, typed C + independent exact-c on all live calls; "
                        "legacy object is not UB-sanitized or asserted conforming")
    doc = json.dumps(report, indent=2)+"\n"
    (HERE/"short-host-receipt.json").write_text(doc, encoding="ascii", newline="\n")
    print(doc, end="")


if __name__ == "__main__":
    main()
