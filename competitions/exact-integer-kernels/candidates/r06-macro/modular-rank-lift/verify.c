/* Host-only verification. Wide expressions here are not part of the probe. */
#include <stdint.h>
#include <stddef.h>

extern const uint32_t mrl_bank[3][768];
uint32_t mrl_tanh(uint32_t);
uint32_t mrl_sigmoid(uint32_t);
uint32_t unguarded_tanh(uint32_t);
uint32_t unguarded_sigmoid(uint32_t);
uint32_t eik_tanh(uint32_t);
uint32_t eik_sigmoid(uint32_t);

uint32_t closed_tanh(uint32_t w)
{
    uint32_t r = mrl_tanh(w);
    return r > 1u ? r : eik_tanh(w);
}

uint32_t closed_sigmoid(uint32_t w)
{
    uint32_t r = mrl_sigmoid(w);
    return r > 1u ? r : eik_sigmoid(w);
}

static int64_t flr(int64_t x, unsigned b)
{
    int64_t den = INT64_C(1) << b;
    return x >= 0 ? x / den : -((-x + den - 1) / den);
}

static uint32_t expected(int64_t wide, int64_t err, unsigned m, unsigned d,
                         unsigned lane, int64_t coarse, uint32_t *margin)
{
    unsigned s = 21u+d, e = m-d;
    int64_t step = INT64_C(1)<<s;
    int64_t v = wide + step/2;
    int64_t dist = v - flr(coarse,d)*step;
    if (dist < 0)
        dist = -dist;
    if (dist > INT32_MAX)
        return UINT32_MAX;  /* Fail even if a wrong wrap happens to round correctly. */
    if ((uint32_t)dist > *margin)
        *margin = (uint32_t)dist;
    if (flr(v-err,s) != flr(v+err,s))
        return 1;
    uint32_t q = (uint32_t)flr(v,s);
    if (lane == 0)
        return UINT32_C(0x3f000000) + q;
    if (lane == 1)
        return ((125u-e)<<23) + (1u<<(23u+e)) - q;
    return (((126u-e)<<23) + q) | (lane == 3 ? UINT32_C(0x80000000) : 0);
}

/* out: four (seam, uncertain, accepted) groups, ring crossings, max centered diff. */
uint32_t sweep_model(uint32_t j, uint32_t *out, uint32_t *diag)
{
    uint32_t mt = mrl_bank[1][j];
    uint32_t pc = mrl_bank[2][j];
    uint32_t l = mrl_bank[0][j];
    unsigned m = ((mt>>23)&3)+2u;
    unsigned which = (mt>>25)&1u;
    unsigned dt = which ? 0 : m-1, dd = which ? m-1 : 0;
    int64_t err = (int64_t)(mt>>26) << 14;
    int64_t p = (int64_t)(pc&131071u)*INT64_C(4294967296)+l;
    int64_t a = mt&8388607u, c = pc>>17;
    int64_t low = INT64_MAX, high = INT64_MIN;
    uint32_t origin = UINT32_C(0x3e800000) + j*32768u;
    for (uint32_t u = 0; u < 32768; ++u) {
        int64_t t = (int64_t)u - 16384;
        uint32_t w = origin + u;
        uint32_t z = w + UINT32_C(0x00800000);
        uint32_t actual[] = {mrl_sigmoid(z), mrl_sigmoid(z|UINT32_C(0x80000000)),
                             mrl_tanh(w), mrl_tanh(w|UINT32_C(0x80000000))};
        uint32_t want[4] = {0,0,0,0};
        if (mt) {
            int64_t wide = p+t*(a-flr(c*t,15));
            int64_t g = flr(p,21)+flr((a/64)*t,15);
            if (wide < low) low = wide;
            if (wide > high) high = wide;
            want[0] = expected(wide,err,m,m,0,g,&out[13]);
            want[1] = expected(wide,err,m,dd,1,g,&out[13]);
            want[2] = expected(wide,err,m,dt,2,g,&out[13]);
            want[3] = want[2] <= 1 ? want[2] : want[2]|UINT32_C(0x80000000);
        }
        for (unsigned lane = 0; lane < 4; ++lane) {
            if (actual[lane] != want[lane] || want[lane] == UINT32_MAX) {
                diag[0] = w;
                diag[1] = lane;
                diag[2] = actual[lane];
                diag[3] = want[lane];
                return 1;
            }
            ++out[3*lane+(actual[lane] <= 1 ? actual[lane] : 2)];
        }
    }
    if (mt)
        out[12] = (uint32_t)(flr(high,32)-flr(low,32));
    return 0;
}

/* exact-c is a separate, unchanged object. Take complete predetermined
   rows, and call the actual closed wrapper (not just assert its predicate). */
uint32_t sweep_exact(uint32_t j, uint32_t lane, uint32_t *out)
{
    const uint32_t sig = lane < 2;
    uint32_t w0 = (UINT32_C(0x3e800000)+j*32768u+(sig<<23)) | ((lane&1u)<<31);
    uint32_t (*const trial)(uint32_t) = sig ? mrl_sigmoid : mrl_tanh;
    uint32_t (*const unsafe)(uint32_t) = sig ? unguarded_sigmoid : unguarded_tanh;
    uint32_t (*const fallback)(uint32_t) = sig ? eik_sigmoid : eik_tanh;
    uint32_t (*const closed)(uint32_t) = sig ? closed_sigmoid : closed_tanh;
    for (uint32_t t = 0; t < 32768; ++t) {
        uint32_t w = w0+t;
        uint32_t r = trial(w), exact = fallback(w), got = closed(w);
        if (got != exact || (r > 1 && r != exact)) {
            out[8] = w; out[9] = got; out[10] = exact; out[11] = r;
            return 1;
        }
        ++out[r <= 1 ? r : 2];
        if (r == 1) {
            uint32_t bare = unsafe(w);
            if (bare != exact) {
                if (out[3]++ == 0) {
                    out[4] = w; out[5] = bare; out[6] = exact;
                }
            }
        }
    }
    return 0;
}
