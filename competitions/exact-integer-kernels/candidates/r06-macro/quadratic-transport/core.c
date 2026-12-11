#include <stdint.h>

struct qt_head { uint32_t B; int32_t L; int16_t A, C; };
struct qt_tail { int16_t b, w, h, bias; };
_Static_assert(sizeof(struct qt_head) == 12 && sizeof(struct qt_tail) == 8, "row layout");
_Static_assert((-1 >> 15) == -1 && (int8_t)255u == -1, "signed shift and narrowing");
#include "bank.inc"

/* fn and full are constants in the six diagnostic entries. Zero means decline. */
static uint32_t transport(uint32_t w, uint32_t fn, uint32_t full)
{
    uint32_t pos = (w & 0x7fffffffu) - 0x3f400000u;
    if (pos >= 0x400000u) return 0;
    uint32_t neg = w >> 31;
    uint32_t g = fn == 2 ? 4 : 2*fn + neg;
    uint32_t base = fn == 2 ? ((w & 0x80000000u) | 0x3e800000u)
        : neg ? 0x3e000000u : fn ? 0x3e800000u : 0x3f800000u;
    uint32_t i = (g << 6) + (pos >> 16);
    const struct qt_head *h = qt_heads+i;
    int32_t t = (int32_t)(w & 65535u) - 32768;
    int32_t n1 = h->L + h->C*t;
    int32_t n0 = (n1 >> 15)*t;
    uint32_t p = h->B + (uint32_t)(h->A*t) + (uint32_t)(n0 >> 15);
    if (((p+2u) & 255u) >= 4u) return base+(p >> 8);
    if (!full) return 0;
    const struct qt_tail *c = qt_tails+i;
    int32_t v = c->h + ((c->w*t) >> 15);
    v = ((n1 >> 3) & 4095) + c->bias + ((v*t) >> 15);
    int32_t z = (int8_t)p*32768 + (n0 & 32767) + c->b + ((v*t) >> 12);
    return base+((p+128u) >> 8)-(z < 0);
}

#define ENTRIES(name, f) \
    uint32_t hot_##name(uint32_t w) { return transport(w, f, 0); } \
    uint32_t full_##name(uint32_t w) { return transport(w, f, 1); }
ENTRIES(exp, 0)
ENTRIES(sigmoid, 1)
ENTRIES(tanh, 2)
