"""Recompile and compare all central words against #50; independent exact-c as well."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json

from body import make
from cert import HERE, digest, read_ref

spec = spec_from_file_location("check_short", HERE/"check-short.py")
host = module_from_spec(spec)
spec.loader.exec_module(host)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--full-exact", action="store_true")
    p.add_argument("--phase", action="store_true", help="check the sign-known re-centered alternative")
    a = p.parse_args()
    src = [HERE/"body.c", HERE/"body-legacy.c"]
    new, old, _ = make()
    if a.phase:
        from phase import make as phase_make
        new, _, _, _ = phase_make()
        src[0] = HERE/"body-phase.c"
    assert [s.read_bytes() for s in src] == [c.encode("ascii") for c in (new, old)]
    with host.work_area() as (work, env):
        build = [host.CC, *host.CF]

        def run(argv):
            return host.run(argv, work, env)

        objs = []
        for prefix, ref, defs in (("p0", "#50", ["-DEIK_SEL=0"]),
                                  ("p1", "#50", ["-DEIK_SEL=1"]),
                                  ("exact", "exact-c", [])):
            obj = prefix+".o"
            run([*build, *defs, *host.rename(prefix), "-c", str(read_ref(ref)), "-o", obj])
            objs.append(obj)
        run([*build, *host.TRAP, "-static", str(HERE/"check-body.c"), *(str(s) for s in src),
             *objs, "-o", "verify.exe"])
        report = json.loads(run([str(work/"verify.exe"), "full" if a.full_exact else "grid"]))
        gcc = run([host.CC, "--version"]).splitlines()[0]
    report.update(
        seed=None, independently_compared_all_accepted_to_exact_c=a.full_exact,
        source_sha256={s.name:digest(s.read_bytes()) for s in src}, gcc=gcc,
        reference_sha256={s:digest(read_ref(s).read_bytes()) for s in ("#50", "exact-c", "header")},
        candidate_flags=host.TRAP, scope="typed arithmetic probes; not a conforming #50 full-entry audit")
    text = json.dumps(report, indent=2)+"\n"
    tag = ("-phase" if a.phase else "") + ("-full" if a.full_exact else "-grid")
    (HERE/f"body-host{tag}.json").write_text(text, encoding="ascii", newline="\n")
    print(text, end="")


if __name__ == "__main__":
    main()
