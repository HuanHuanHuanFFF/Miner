"""Apply one checked addressing repair to the three frozen sources. No CFG pruning here."""

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUBLIC_50 = HERE.parents[2] / "r03-90m/analysis/public-champion-50.c"
INPUTS = {
    "base_fixed": (PUBLIC_50, "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3",
                   "base-fixed.c"),
    "prune": (HERE.parent / "prune.c", "3eff49e9588d1e292c3d424865e9972bbeceb07a2300088da556fd4dee4a3d0b",
              "prune.c"),
    "cfg": (HERE.parent / "entry.c", "b3bf66143646b28f79499b1ad748a264bb65c3e3eb1b739ca4eb3d1c79ba52bf",
            "entry.c"),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pinned_inputs():
    result = {}
    for label, (path, digest, _) in INPUTS.items():
        raw = path.read_bytes()
        if sha(raw) != digest:
            raise ValueError(f"{path}: SHA-256 drift; refusing to repair")
        result[label] = raw.decode("ascii").replace("\r\n", "\n")
    return result


def sub(s, old, new, n=1):
    assert s.count(old) == n, (old, s.count(old), n)
    return s.replace(old, new)


def sub_re(s, pattern, new, n=1):
    s, count = re.subn(pattern, new, s)
    assert count == n, (pattern, count, n)
    return s


def rv(s, label):
    # The surviving pb/pt_ table bases start at the *whole* ex8_r object.
    # Keep that byte view (and the original #50's dead edges) rather than
    # recoding its residual data flow solely for one of the three variants.
    s = sub(s, "const uint8_t *", "const unsigned char *",
            {"base_fixed": 20, "prune": 18, "cfg": 23}[label])
    s = sub(s, "(ex8_r.row + (2u * sn)) - 15u", "ex8_r.row + (2u * sn - 15u)")
    s = sub(s, "*((const uint32_t *) ((((const unsigned char *) ex8_r.hi) + 1020u) - ((Y >> 14) & 0x3FCu)))",
            "ex8_r.hi[255u - ((Y >> 16) & 255u)]")
    for bias in ("0x2000u", "0x2040u"):
        s = sub(s, "const struct rx_r *q = (const struct rx_r *) (((((const unsigned char *) ta_r) + 16u) + o_) - "
                f"({bias} << 4));", f"uint32_t j = (o_ >> 4) + 1u - {bias};\n    "
                "const struct rx_r *q = &ta_r[j];")
    s = sub(s, "q[-1].xh", "ta_r[j - 1u].xh", 2)
    return sub(s, "(const struct rl_r *) (((const unsigned char *) kr_r) + ((t >> 19) & 0x60u))",
               "&kr_r[((t >> 19) & 0x60u) >> 4]")


def thumb(s, label):
    base = label == "base_fixed"
    cfg = label == "cfg"

    # Aux-only offsets. The masks and shifts also give a bounds proof.
    for old, new in (
        ("*((const uint32_t *) (((const uint8_t *) (&t_eps[0].t_aux)) + ((((uint32_t) kp) << 23) >> 19)))",
         "t_eps[((uint32_t) kp) & 511u].t_aux"),
        ("*((const uint32_t *) (((const uint8_t *) (&t_eps[0].t_aux)) + (n >> 19)))",
         "t_eps[n >> 23].t_aux"),
        ("*((const uint32_t *) (((const uint8_t *) (&t_eps[0].t_aux)) + (m << 4)))",
         "t_eps[m].t_aux"),
        ("*((const uint32_t *) (((const uint8_t *) (&(*(&t_eps[0])).t_aux)) + ((t_kb & 511u) << 4)))",
         "t_eps[t_kb & 511u].t_aux"),
        ("*((const uint32_t *) (((t_dk & 511u) << 4) + new_var16))",
         "t_eps[t_dk & 511u].t_aux"),
        ("struct t_dk2{uint32_t t_C;uint32_t t_K;const uint8_t *t_tb;};",
         "struct t_dk2{uint32_t t_C;uint32_t t_K;};"),
        ("t_dkn={1488522236u,0xfbffu,(const uint8_t *)&t_eps[0].t_aux};",
         "t_dkn={1488522236u,0xfbffu};"),
    ):
        s = sub(s, old, new)
    s = sub(s, "  const uint8_t *t_dt;\n", "")
    s = sub(s, "  const uint8_t *new_var16;\n", "")
    s = sub(s, "    const uint8_t *t_dt, *new_var16;\n", "", int(cfg))
    s = sub(s, "    t_dt = t_d2->t_tb;\n", "")
    s = sub(s, "    new_var16 = t_dt;\n", "")
    s = sub(s, "        t_dt = (const uint8_t *) t_r;\n", "", int(base))

    # The three original physical bases were 12 (xrow), 4 (xkm), 10 (xkq).
    # At the two shared loads their sum with (t_kb >> 19) is always
    # 16*(t_kb >> 23)+12 on a real ingress. See prove.py, including s==15.
    s = sub(s, "struct t_xks{uint32_t t_k3;uint32_t t_k4;const uint8_t *t_tb;};",
            "struct t_xks{uint32_t t_k3;uint32_t t_k4;};")
    s = sub(s, "t_xkm={0x8000fbffu,0u-2977044472u,(const uint8_t *)&t_eps[0].t_v},"
            "t_xkq={0x2000fc00u,2977044472u,((const uint8_t *)&t_eps[0].t_aux)-2};",
            "t_xkm={0x8000fbffu,0u-2977044472u},t_xkq={0x2000fc00u,2977044472u};")
    s = sub(s, "struct t_xr{uint32_t t_rC;const uint8_t *t_rb;", "struct t_xr{uint32_t t_rC;")
    s = sub(s, "(const uint8_t *)&t_eps[0].t_aux,", "", 12)
    s = sub(s, "  const uint8_t *t_tb;\n", "")
    s = sub(s, "      t_tb = t_rp->t_rb;\n", "")
    s = sub(s, "      t_tb = t_rq->t_rb;\n", "")
    s = sub(s, "      t_tb = t_kp->t_tb;\n", "")
    s = sub(s, "    t_tb = t_kp->t_tb;\n", "")
    s = sub(s, "        t_tb = (const uint8_t *) (&t_eps[t_w & 255u]);\n", "", 2 * int(base))
    s = sub(s, "*((const uint32_t *) (t_tb + (t_kb >> 19)))", "t_eps[t_kb >> 23].t_aux", 2)

    # Struct members are not a uint32_t array, even if contiguous. Keep the
    # original field order and select each member by name.
    s = sub(s, "const uint32_t *t_r", "const struct t_ep *t_r", 5)
    for i, (field, n) in enumerate(zip(("t_q", "t_v", "t_p", "t_aux"), (8, 7, 7, 1))):
        s = sub(s, f"t_r[{i}]", f"t_r->{field}", n)
    s = sub(s, "t_r = &t_eps[t_w & 255u].t_q;", "t_r = &t_eps[t_w & 255u];", 2 * int(base))

    # Typed descriptor bases, including interior/last rows of t_eps.
    for tag in ("t_bk", "t_bm", "t_sk", "t_sj", "t_sm", "t_sn", "t_m1"):
        s = sub_re(s, rf"(struct {tag}\{{[^{{}}\n]*)const uint8_t \*", r"\1const struct t_ep *")
    for name, i in (("t_eps", 728), ("t_eps", 727), ("t_eps", 383), ("t_eps", 475), ("t_srow", 16)):
        s = sub(s, f"(const uint8_t *)({name}+{i})", f"&{name}[{i}]")
    s = sub(s, "(const uint8_t *)t_srow", "t_srow")
    for i in (512, 514, 522, 554):
        s = sub(s, f"(const uint8_t *)&t_eps[{i}].t_aux", f"&t_eps[{i}]")
    s = sub(s, "return *((const uint32_t *) (((const uint8_t *) t_tanh_sg) + t_o));",
            "return t_tanh_sg[t_o >> 2];")

    # Tanh high, central and low regions.
    s = sub(s, "const uint8_t *t_b = t_bp->t_p;", "const struct t_ep *t_b = t_bp->t_p;")
    s = sub(s, "&(((const struct t_ep *) t_b) + (((int32_t) t_s) >> 17))->t_q",
            "t_b + (((int32_t) t_s) >> 17)")
    s = sub(s, "*((const uint32_t *) (t_b + ((t_w >> 31) << 3)))",
            "(t_w >> 31) ? t_b->t_p : t_b->t_q")
    s = sub(s, "new_var13 = (const uint32_t *) (t_b + t_es);",
            "new_var13 = t_es ? &t_b->t_p : &t_b->t_q;")
    s = sub(s, "const struct t_ep *t_bb = (const struct t_ep *) t_b;", "const struct t_ep *t_bb = t_b;", 2)
    s = sub(s, "(const uint32_t *) (((const uint8_t *) t_eps) + (((t_w >> 11) >> 1) & 0x1FF0u))",
            "&t_eps[(t_w >> 16) & 511u]")
    s = sub(s, "(const uint32_t *) (((const uint8_t *) t_eps) + ((t_w >> 12) & 0x1FF0u))",
            "&t_eps[(t_w >> 16) & 511u]")
    s = sub(s, "const uint8_t *t_a = new_var2->t_a;", "const struct t_ep *t_a = new_var2->t_a;")
    s = sub(s, "(*((const uint32_t *) t_a))", "t_a[0].t_aux")
    s = sub(s, "(*((const uint32_t *) (t_a + (t_i << 4))))", "t_a[t_i].t_aux")
    s = sub(s, "  const uint8_t *new_var4;\n", "  const struct t_ep *new_var4;\n")
    s = sub(s, "const uint8_t *t_p2 = new_var4;", "const struct t_ep *t_p2 = new_var4;")
    s = sub(s, "(const uint32_t *) (t_p2 + ((t_w >> 16) & t_k1))",
            "&t_p2[((t_w >> 16) & t_k1) >> 4]")

    # Sigmoid high, central and middle regions.
    s = sub(s, "const uint8_t *t_b = t_sj->t_p;", "const struct t_ep *t_b = t_sj->t_p;")
    s = sub(s, "((const struct t_ep *) t_b) - (t_s >> 16)", "t_b - (t_s >> 16)")
    s = sub(s, "t_r = &new_var6->t_q;", "t_r = new_var6;")
    s = sub(s, "*((const uint32_t *) (t_b + 16))", "t_b[1].t_q")
    s = sub(s, "(const struct t_ep *) t_sq->t_b", "t_sq->t_b")
    s = sub(s, "&(t_nb + (((int32_t) t_s) >> 16))->t_q", "t_nb + (((int32_t) t_s) >> 16)")
    s = sub(s, "const uint8_t *t_b9;", "const struct t_ep *t_b9;")
    s = sub(s, "t_b9 = (const uint8_t *) t_r;", "t_b9 = t_r;", int(base))
    s = sub(s, "&(((const struct t_ep *) t_b9) - (t_s >> 16))->t_q", "t_b9 - (t_s >> 16)")
    s = sub(s, "(const uint32_t *) (t_b9 - ((t_s >> 12) & t_m9))", "t_b9 - (((t_s >> 12) & t_m9) >> 4)")
    s = sub(s, "const uint8_t *t_p3 = t_so->t_p;", "const struct t_ep *t_p3 = t_so->t_p;")
    s = sub(s, "(const uint32_t *) (t_p3 + ((t_w >> 16) & t_k3))",
            "&t_p3[((t_w >> 16) & t_k3) >> 4]")
    s = sub(s, "struct t_s2k{uint32_t t_m,t_c;const uint8_t *t_p;};",
            "struct t_s2k{uint32_t t_c;const struct t_cbank *t_p;};")
    s = sub(s, "t_sk2={12u,0xFFFF8000u,(const uint8_t *)t_crows};",
            "t_sk2={0xFFFF8000u,t_crows};")
    s = sub(s, "          uint32_t t_m12 = (*t_s2).t_m;\n", "")
    s = sub(s, "const uint8_t *t_pc = t_s2->t_p;", "const struct t_cbank *t_pc = t_s2->t_p;")
    s = sub(s, "(const struct t_cbank *) (t_pc + (t_V * t_m12))", "&t_pc[t_V]")
    assert not re.search(r"const uint8_t \*|\*\(\(const uint32_t \*\)|t_r\[[0-3]\]", s)
    return s


def validate(before, after):
    # Not an equivalence proof. Catch accidental edits to tables, conditions,
    # entry routing and labels in the three byte-pinned versions.
    before = sub(before, "if (((int32_t) (t_f - t_r[3])) < 0)",
                 "if (((int32_t) (t_f - t_r->t_aux)) < 0)")
    for pattern in (r"^(?:[ \t]*(?:if|else|goto|while)\b.*|[ \t]*\w+:[ \t]*|#.*)$",
                    r"^uint32_t eik_\w+\(uint32_t w\).*$"):
        assert re.findall(pattern, before, re.M) == re.findall(pattern, after, re.M)
    for table in ("ex8_r", "ext_r", "tl_r", "tld_r", "ta_r", "kr_r", "sx_r", "sq_r", "tsr_r",
                  "small_exp_rows", "t_eps", "t_srow", "t_crows", "t_exp_lo"):
        pattern = rf"^static const [^\n]*\b{table}(?:\[[^\n]*\])?\s*=\s*\{{.*?^\s*\}}+\s*;"
        old = re.search(pattern, before, re.M | re.S)
        assert old is not None, table
        assert after.count(old.group()) == 1, table


def generate():
    out = {}
    for label, old in pinned_inputs().items():
        a, b = old.split("static const struct t_ep t_eps[]={")
        new = rv(a, label) + "static const struct t_ep t_eps[]={" + thumb(b, label)
        validate(old, new)
        out[label] = new.encode("ascii")
    return out


def json_write(name, record):
    (HERE / name).write_bytes((json.dumps(record, indent=2) + "\n").encode("ascii"))


def main():
    result = generate()
    record = {}
    for label, data in result.items():
        _, digest, name = INPUTS[label]
        (HERE / name).write_bytes(data)
        record[label] = {"file": name, "input_sha256": digest, "sha256": sha(data), "bytes": len(data)}
    json_write("sources.json", record)
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
