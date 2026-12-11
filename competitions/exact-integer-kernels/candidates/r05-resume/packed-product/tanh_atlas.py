"""Fit four curvature classes in the packed operand of the signed residual tanh."""
import hashlib
import json
from decimal import Decimal, localcontext
from fractions import Fraction as R
from pathlib import Path

HERE = Path(__file__).resolve().parent
LO, H, ROW, WARP_STEP = 0x3F000000, 1 << 24, 4096, 16
F, Q, U32 = 32, 1 << 20, (1 << 32) - 1
GUARD = R(5, 64)
K = (R(11, 8), R(-21, 16), R(-1), R(-11, 16))


def tanh_bounds(word):
    # e^(2x) encloses tanh via a monotone rational map. The binary argument
    # is converted exactly at 72 decimal digits; Decimal.exp is nearest-even.
    with localcontext() as ctx:
        ctx.prec = 72
        x2 = 1 + Decimal(2 * (word - LO)) / H
        v = x2.exp()
        a, b = R(v.next_minus()), R(v.next_plus())
    return (a-1)/(a+1), (b-1)/(b+1)


def nearby(s, ip, target, lo, hi, cls, cap, q=Q):
    # s may be negative. With v2(s) removed, the inverse enumerates all
    # lifts in exactly one 14-bit window. ip includes F*c and the 128 bias.
    den = s & -s
    mod = q // den
    inv = pow(s // den, -1, mod)
    near = round(R(target - ip, den))
    start = cls << 14
    for i in range(cap // den + 2):
        for z in (near + i, near - i) if i else (near,):
            if abs(ip + z * den - target) > cap:
                continue
            l = start + (inv * z - start) % mod
            while l < start + 16384:
                p0 = (ip + s * l) & U32
                if lo <= p0 <= hi:
                    return l, p0
                l += mod
    return None


def generate():
    n, h = ROW // 2, R(1, H)
    g = [[round(F * k * R((2 * r + WARP_STEP - 1)**2, 4 * H))
          for r in range(-n, n, WARP_STEP)] for k in K]
    # For exact tanh z in [0,1], f''' = -2 + 8*z² - 6*z⁴, |f'''| <= 2.
    # Expressed in output ULP the 3rd-order remainder <= 2 |r|³ / (3 H²).
    cubic = R(2*n**3, 3*H**2)
    rows, drops, max_err = [], {}, R(0)
    used_class = [0] * 4
    wc = [v + 128 for tab in g for v in tab]
    for j in range((1 << 23) // ROW):
        wl = LO + j*ROW
        c = wl + n
        bot, top = tanh_bounds(wl)[0], tanh_bounds(wl + ROW-1)[1]
        a, b = tanh_bounds(c)
        if bot < R(1, 2) <= top:
            drops[j] = "output-binade crossing"
            rows.append((0, 0))
            continue
        e = -2 if top < R(1, 2) else -1
        h_over_u = 1 << (-1-e)
        dl, dh = [(1-y*y)*h_over_u for y in (b, a)]
        m0, m1 = [y * (1 << (23-e)) + R(1, 2) for y in (a, b)]
        # Choose the nearest class under the rigorous residual coefficient
        # enclosure. D*tanh(c) is the magnitude of the quadratic term.
        err_cls = [
            max(abs(d*y - (d-1)*k) for d in (dl, dh) for y in (a, b))
            for k in K
        ]
        order = sorted(range(4), key=err_cls.__getitem__)
        s0 = round(((dl + dh)/2 - 1)*Q/F)
        for cls in order:
            k = K[cls]
            # Radius n; |r^2-mid^2| <= 2*n*(STEP-1)/2.
            err_w = R(1, 2*F) + abs(k) * R(n * (WARP_STEP-1), H)
            tmin = -n*F - max(g[cls])
            tmax = (n-1)*F - min(g[cls])
            for s in (s0, s0-1, s0+1):
                if not -32768 <= s <= 32767 or s == 0:
                    continue
                ds = max(abs(d-1 - R(s*F, Q)) for d in (dl, dh))
                err = (cubic + err_cls[cls]*n*n/H
                       + max(abs(dl-1), abs(dh-1))*err_w
                       + ds*R(max(abs(tmin), abs(tmax)), F))
                cap = int(min(R(1, 64), GUARD-err)*Q)-1
                if cap < 0:
                    continue
                d0 = (s & 65535) << 16
                ip = (s * (d0 + F*c - 128)) & U32
                delta_l, delta_h = sorted((s*tmin, s*tmax))
                fit = nearby(s, ip, round((m0 % 1)*Q), max(0,-delta_l),
                             min(U32,U32-delta_h), cls, cap)
                if fit is None:
                    continue
                low, p0 = fit
                assert p0 == (s * (d0 + low + F*c - 128)) & U32
                assert low >> 14 == cls
                u = round(m0 - R(p0, Q))
                er_phase = max(abs(y - u - R(p0, Q)) for y in (m0,m1))
                assert err+er_phase < GUARD
                max_err = max(max_err, err+er_phase)
                base = ((e + 126) << 23) + u - c
                assert -(1 << 23) <= base < 0
                rows.append((d0 | low, base & 0xFFFFFF))
                used_class[cls] += 1
                break
            else:
                continue
            break
        else:
            drops[j] = "no continuous phase in a class window"
            rows.append((0, 0))
    assert len(wc) <= len(rows) and 0 <= min(wc) <= max(wc) <= 255
    words = [(op, y | ((wc[j] if j < len(wc) else 0) << 24))
             for j, (op,y) in enumerate(rows)]
    table = """static const struct { uint32_t op, tail; } tanh_atlas[2048] = {
%s
};""" % "\n".join(f"    {{0x{d:08x}u,0x{t:08x}u}}," for d, t in words)
    src = (HERE / "tanh-atlas.in.c").read_text(encoding="ascii").replace("@TABLE@", table)
    out = HERE / "tanh-atlas.c"
    out.write_bytes(src.encode("ascii"))
    report = {
        "source": out.name, "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
        "domain": ["3f000000","3f7fffff"], "guard_ulp": str(GUARD),
        "max_proven_error_ulp": float(max_err),
        "disabled_rows": drops, "rows_in_class": used_class,
        "curvature_class": list(map(str,K)),
        "table_bytes": len(words)*8, "atlas_bytes_overlaid": len(wc),
    }
    text = json.dumps(report, indent=2)+"\n"
    out.with_suffix(".json").write_bytes(text.encode("ascii"))
    print(text, end="")


if __name__ == "__main__":
    generate()
