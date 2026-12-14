"""Generate a separable exp prototype, or insert it over byte-pinned parent #50."""
import argparse
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_HALF_EVEN
from pathlib import Path
import hashlib

PARENT = '88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3'
ENTRY = b'uint32_t eik_exp(uint32_t w)\n{\n'

def coefficients(precision):
    with localcontext() as ctx:
        ctx.prec = precision
        two = Decimal(2)
        ln2 = two.ln()
        a, bias, b = [], [], []
        for k in range(-1024, 1024):
            x = Decimal(k) / 128
            e = int((x / ln2).to_integral_value(rounding=ROUND_FLOOR))
            a.append(int((x.exp()*two**(31-e)).to_integral_value(rounding=ROUND_HALF_EVEN)))
            bias.append(e+127)
        for j in range(256):
            b.append(int(((Decimal(j)/32768).exp()*two**31).to_integral_value(rounding=ROUND_HALF_EVEN)))
        return a, bias, b

def array(typ, name, values):
    lines = [f'static const {typ} {name}[{len(values)}] = {{']
    for i in range(0, len(values), 8):
        lines.append('    '+', '.join(f'{n}u' for n in values[i:i+8])+',')
    return '\n'.join(lines)+'\n};\n'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--parent', type=Path)
    parser.add_argument('--product', choices=('wide', 'split32'), default='wide')
    args = parser.parse_args()
    a, bias, b = coefficients(80)
    assert (a, bias, b) == coefficients(140), 'Coefficient precision disagreement'
    source = (array('uint32_t', 'eik_r03_factor_a', a)
              +array('uint8_t', 'eik_r03_factor_bias', bias)
              +array('uint32_t', 'eik_r03_factor_b', b)).encode()
    source += Path(__file__).with_name('factor_exp.c').read_bytes()
    if args.product == 'split32':
        before = b'''    uint64_t product = (uint64_t)a * c;
    uint32_t carry = (uint32_t)(product >> 63);
    uint32_t mantissa = (uint32_t)(product >> (31u + carry));'''
        after = b'''    /* exp(fine+residual) is near 1. The low-low partial product
     * contributes less than two Q31 units and is covered by the interval. */
    uint32_t d = c - 0x80000000u;
    uint32_t ah = a >> 16, al = a & 65535u;
    uint32_t dh = d >> 16, dl = d & 65535u;
    uint32_t high = ah * dh;
    uint32_t cross0 = ah * dl, cross1 = al * dh;
    uint32_t correction = (high << 1) + (cross0 >> 15) + (cross1 >> 15)
        + (((cross0 & 32767u) + (cross1 & 32767u)) >> 15);
    uint32_t mantissa = a + correction;
    uint32_t carry = mantissa < a;
    if (carry) mantissa = (mantissa >> 1) | 0x80000000u;'''
        assert source.count(before) == 1
        source = source.replace(before, after)
        source = source.replace(b'eight-Q31-unit', b'ten-Q31-unit')
        source = source.replace(b'mantissa + 136u) & 255u) <= 16u', b'mantissa + 138u) & 255u) <= 20u')
    if args.parent:
        parent = args.parent.read_bytes()
        assert hashlib.sha256(parent).hexdigest() == PARENT
        assert parent.count(ENTRY) == 1
        source = parent.replace(ENTRY, source+b'\n'+ENTRY+b'    uint32_t answer = eik_r03_factor_exp(w);\n    if (answer) return answer;\n')
    else:
        source += b'\nuint32_t probe_exp(uint32_t w) { return eik_r03_factor_exp(w); }\n'
    args.output.write_bytes(source)
    print(hashlib.sha256(source).hexdigest(), len(source), str(args.output))

if __name__ == '__main__':
    main()
