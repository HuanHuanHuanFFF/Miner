"""Build the R02 negative exp cell probe or reconstruct it over public parent #50."""

import argparse
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_EVEN, localcontext
import hashlib
from pathlib import Path


PARENT_DIGEST = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
ENTRY_POINT = b"uint32_t eik_exp(uint32_t w)\n{\n"
PREFIX = """struct eik_r02_exp_row {
    uint32_t value;
    uint32_t slope;
    uint32_t curve;
};

static const struct eik_r02_exp_row eik_r02_exp_rows[512] = {
"""
DISPATCH = b"""    uint32_t answer = eik_r02_exp_cell(w);
    if (answer != 0)
        return answer;
"""


def coefficients(precision, degree):
    rows = []
    with localcontext() as ctx:
        ctx.prec = precision
        log2 = Decimal(2).ln()
        for input_exponent in (0, 1):
            start = Decimal(2) ** input_exponent
            step = start / 256
            for segment in range(256):
                x = -(start + step * segment)
                output_exponent = int((x / log2).to_integral_value(rounding=ROUND_FLOOR))
                exact = x.exp() * Decimal(2) ** (31 - output_exponent)
                c1 = exact * step
                c2 = exact * step**2 / 2
                c3 = exact * step**3 / 6
                terms = (exact, c1, c2, c3)
                if degree == 2:
                    terms = (exact - c3 / 32, c1 - c3 * 9 / 16, c2 - c3 * 3 / 2, Decimal(1))
                value, slope, quadratic, cubic = (
                    int(term.to_integral_value(rounding=ROUND_HALF_EVEN)) for term in terms
                )
                assert 0x80000000 <= value < 0xfffffff9
                assert 0 < cubic < quadratic < slope < (1 << 25)
                assert quadratic <= (1 << 17) and cubic < (1 << 9)
                bias = output_exponent + 127
                if degree == 2:
                    # Exclude cells crossing a power of two. The C probe can use one fixed
                    # rounding shift and exponent when the complete cell stays in one binade.
                    full_cell_low = value - slope + quadratic - 14
                    if full_cell_low < 0x80000000:
                        rows.append((0, 0, 0))
                    else:
                        rows.append((value - 0x80000000, slope | (bias << 25), quadratic))
                else:
                    rows.append((value, slope | (bias << 25), quadratic | (cubic << 18)))
    return rows


def build_probe(degree):
    rows = coefficients(80, degree)
    if rows != coefficients(140, degree):
        raise ValueError("rounded coefficients changed under higher precision")
    table = "".join("    {0x%08xu, 0x%08xu, 0x%08xu},\n" % row for row in rows)
    kernel = "fast_exp_quadratic.c" if degree == 2 else "fast_exp.c"
    source = Path(__file__).with_name(kernel).read_bytes()
    return (PREFIX + table + "};\n\n").encode("ascii") + source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--degree", type=int, choices=(2, 3), default=3)
    parser.add_argument("--parent", type=Path, help="raw official download of submission #50")
    args = parser.parse_args()
    probe = build_probe(args.degree)
    if args.parent is not None:
        parent = args.parent.read_bytes()
        if hashlib.sha256(parent).hexdigest() != PARENT_DIGEST:
            parser.error("unexpected parent SHA-256")
        if parent.count(ENTRY_POINT) != 1:
            parser.error("expected exactly one exp wrapper")
        replacement = probe + b"\n" + ENTRY_POINT + DISPATCH
        source = parent.replace(ENTRY_POINT, replacement)
    else:
        source = probe + b"\nuint32_t probe_exp(uint32_t w) { return eik_r02_exp_cell(w); }\n"

    with args.output.open("xb") as output:
        output.write(source)
    print(hashlib.sha256(source).hexdigest())


if __name__ == "__main__":
    main()
