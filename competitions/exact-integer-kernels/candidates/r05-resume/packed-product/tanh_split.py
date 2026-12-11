"""Unequal row partition on the same 16 KiB table, not a larger atlas."""
import hashlib
import json
from fractions import Fraction as R

from tanh_atlas import K, LO, H, HERE, U32, WARP_STEP, nearby, tanh_bounds

# off in units 2^-24, input shift b, product scale q, RNE exclusion,
# curvature coefficients keyed by their 14-bit phase window, atlas offset.
PARTS = (
    (0, 1<<20, 11, 20, R(3,64), {0:K[0], 1:R(-23,16)}, 0),
    (1<<20, 6<<20, 12, 20, R(5,64), {1:K[1], 2:K[2], 3:K[3]}, 0),
    (6<<20, 8<<20, 13, 19, R(1,8), {0:K[3], 1:R(-19,32)}, 1024),
)


def c_body(meta):
    body = """uint32_t eik_tanh(uint32_t w)
{
    uint32_t u = w - 0x3f000000u;
    if (u >> 23)
        return 0;
"""
    for k, m in enumerate(meta):
        tabs = m["atlas_start"]
        b, q, f = m["row_bits"], m["q"], m["f"]
        gm = (1 << (b-4))-1
        cm = m["class_mask"] << (b-4)
        gp = m["guard_fixed"]
        limit = (((1<<q)-2*gp) << (32-q))
        cond = m["stop"]
        body += f"    if (u < {cond}u) {{\n" if k != len(meta)-1 else "    {\n"
        body += f"""        uint32_t j = (u >> {b}) + {m["index_delta"]}u;
        uint32_t d = tanh_atlas[j].op;
        uint32_t k = (((d >> {18-b}) & {cm}u) | ((w >> 4) & {gm}u)) + {tabs}u;
        uint32_t g = tanh_atlas[k].tail >> 24;
        uint32_t s = ((d >> 16) ^ 32768u) - 32768u;
        uint32_t p = s * (d + (w << {f}) - g);
        if (((p - 0x{gp:x}u) << {32-q}) >= 0x{limit:08x}u)
            return 0;
        return w + (tanh_atlas[j].tail | 0xff000000u) + (p >> {q});
    }}
"""
    return body+"}\n"


def generate():
    rows, atlas, meta = [], {}, []
    for start, stop, b, q, guard, classes, bias in PARTS:
        n = 1<<b
        radius = n//2
        f = q-15
        F,Q = 1<<f,1<<q
        g = {}
        for cls,k in classes.items():
            col = [round(F*k*R((2*r+WARP_STEP-1)**2,4*H))
                   for r in range(-radius,radius,WARP_STEP)]
            g[cls] = col
            for i, gi in enumerate(col):
                loc = bias+cls*len(col)+i
                assert loc not in atlas and 0 <= gi+128 <= 255
                atlas[loc] = gi+128
        bad = []
        max_err = R(0)
        total = len(rows)
        class_rows = {k:0 for k in classes}
        for dist in range(start,stop,n):
            wl, c = LO+dist, LO+dist+radius
            bl, tr = tanh_bounds(wl)[0], tanh_bounds(wl+n-1)[1]
            if bl < R(1,2) <= tr:
                bad.append(len(rows))
                rows.append((0,0))
                continue
            ey = -2 if tr < R(1,2) else -1
            a,d = tanh_bounds(c)
            hl, hh = [(1-y*y)*(1<<(-1-ey)) for y in (d,a)]
            ml, mh = [y*(1<<(23-ey))+R(1,2) for y in (a,d)]
            s0 = round(((hl+hh)/2-1)*Q/F)
            coeff = {ci:max(abs(y*h-(h-1)*k) for y in (a,d) for h in (hl,hh))
                     for ci,k in classes.items()}
            found = False
            for ci in sorted(coeff,key=coeff.__getitem__):
                k = classes[ci]
                tmin,tmax = -radius*F-max(g[ci]), (radius-1)*F-min(g[ci])
                for s in (s0,s0-1,s0+1):
                    if not -32768 <= s <= 32767 or s == 0:
                        continue
                    pe = max(abs(y-1-R(s*F,Q)) for y in (hl,hh))
                    err = (R(2*radius**3,3*H**2)+coeff[ci]*radius*radius/H
                           + max(abs(hl-1),abs(hh-1))*(R(1,2*F)+abs(k)*radius*(WARP_STEP-1)/H)
                           + pe*R(max(abs(tmin),abs(tmax)),F))
                    cap = int(min(R(1,64),guard-err)*Q)-1
                    if cap < 0:
                        continue
                    du = (s&65535)<<16
                    ip = (s*(du+F*c-128)) & U32
                    dl,dh = sorted((s*tmin,s*tmax))
                    phase = nearby(s,ip,round((ml%1)*Q),max(0,-dl),min(U32,U32-dh),ci,cap,Q)
                    if phase is None:
                        continue
                    low,p0 = phase
                    assert low>>14 == ci and 0 <= p0+dl <= p0+dh <= U32
                    a0 = round(ml-R(p0,Q))
                    eps = max(abs(y-a0-R(p0,Q)) for y in (ml,mh))
                    assert err+eps < guard
                    max_err = max(max_err,err+eps)
                    yb = (((ey+126)<<23) + a0)-c
                    assert -1<<23 <= yb < 0
                    rows.append((du|low,yb&0xffffff))
                    class_rows[ci] += 1
                    found = True
                    break
                if found:
                    break
            if not found:
                bad.append(len(rows))
                rows.append((0,0))
        meta.append({
            "start": start,"stop": stop,"row_bits": b,"q": q,"f": f,
            "guard_fixed": int(guard*Q),"guard_ulp": str(guard),
            "index_delta": total-(start>>b),"atlas_start":bias,
            "class_mask": 1 if len(classes)==2 else 3,
            "class_rows":class_rows,"class_curvature": {ci:str(k) for ci,k in classes.items()},
            "disabled_rows":bad,"max_error_ulp":float(max_err),
        })
    assert len(rows) == 2048 and max(atlas) < len(rows) and len(atlas) == 2048
    assert all(m["index_delta"]>=0 for m in meta)
    # Atlas bytes share the exact same 2048 records rather than a second table.
    words = [(d, z | (atlas[j]<<24)) for j,(d,z) in enumerate(rows)]
    table = "".join(f"    {{0x{d:08x}u,0x{z:08x}u}},\n" for d,z in words)
    c = ("""/* Experimental unequal-shard tanh, zero means MISS. */
static const struct { uint32_t op, tail; } tanh_atlas[2048] = {
""" + table + "};\n\n" + c_body(meta)).encode("ascii")
    out = HERE / "tanh-split.c"
    out.write_bytes(c)
    rep = {"source":out.name,"sha256":hashlib.sha256(c).hexdigest(),
           "domain":["3f000000","3f7fffff"],"table_bytes":8*len(rows),
           "atlas_bytes_overlaid":len(atlas),"partitions":meta}
    txt = json.dumps(rep,indent=2)+"\n"
    out.with_suffix(".json").write_bytes(txt.encode("ascii"))
    print(txt,end="")


if __name__ == "__main__":
    generate()
