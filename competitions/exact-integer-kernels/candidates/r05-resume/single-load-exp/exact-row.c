/* Offline: exhaustive no-guard fit for the packed-word multiplication.
 * This is not an entry. Its input is the unmodified published #50. */
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

uint32_t reference_exp(uint32_t w);

#define Q INT64_C(1048576)
#define SHIFT_MUL INT64_C(32)
#define TWO32 INT64_C(4294967296)
#define WORDS (1u << 23)

static int intersect(uint32_t width, uint32_t i, const uint32_t *ys,
                     int64_t s, int64_t base, int64_t *lo, int64_t *hi)
{
    int64_t r = (int64_t)(width / 2) - i;
    int64_t a = ((int64_t)ys[i] - base)*Q - s*SHIFT_MUL*r;
    if (*lo < a) *lo = a;
    a += Q-1;
    if (*hi > a) *hi = a;
    return *lo <= *hi;
}

static int packed_reachable(uint32_t center, uint32_t meta, uint32_t s,
                            int64_t lo, int64_t hi)
{
    uint32_t initial = s * ((meta << 16) - (center << 5));
    for (int shift = 0; shift <= 1; ++shift) {
        int64_t a = lo + shift*TWO32 - initial;
        int64_t b = hi + shift*TWO32 - initial;
        if (a < 0) a = 0;
        int64_t m = (a+s-1)/s;
        if (meta == 0 && m == 0) m = 1;
        if (m <= 65535 && m*s <= b) return 1;
    }
    return 0;
}

static int exact_row(const uint32_t *ys, uint32_t left, uint32_t width)
{
    int64_t dy = (int64_t)ys[0] - ys[width-1];
    int64_t den = SHIFT_MUL*(width-1);
    int64_t s_min = ((dy-1)*Q + den-1)/den;
    int64_t s_max = ((dy+1)*Q)/den;
    if (s_min < 32768) s_min = 32768;
    if (s_max > 65535) s_max = 65535;
    uint32_t center = left+width/2;
    int saw_line = 0;
    for (int64_t s = s_min; s <= s_max; ++s) {
        for (uint32_t tag = 0; tag < 2; ++tag) {
            uint32_t meta = (uint32_t)(s - 32768) | (tag << 15);
            int64_t base = 0x3dfff800u + (meta << 8);
            int64_t lo = s*SHIFT_MUL*(width/2-1);
            int64_t hi = TWO32-1 - s*SHIFT_MUL*(width/2);
            if (hi < lo) continue;
            /* Exact constraints at a few points first, then all words. */
            uint32_t points[] = {0,width-1,width/2,width/4,3*width/4,
                width/8,3*width/8,5*width/8,7*width/8};
            for (size_t k = 0; k < sizeof points / sizeof points[0]; ++k)
                if (!intersect(width, points[k], ys, s, base, &lo, &hi)) break;
            if (hi < lo) continue;
            for (uint32_t i = 0; i < width; ++i)
                if (!intersect(width, i, ys, s, base, &lo, &hi)) break;
            if (hi < lo) continue;
            saw_line = 1;
            if (packed_reachable(center, meta, (uint32_t)s, lo, hi)) return 2;
        }
    }
    return saw_line;
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    int bits = atoi(argv[1]);
    if (bits < 8 || bits > 12) return 2;
    uint32_t width = 1u << bits;
    uint32_t *ys = malloc(sizeof(*ys)*WORDS);
    if (!ys) return 2;
    for (uint32_t i = 0; i < WORDS; ++i) ys[i] = reference_exp(0xbf800000u + i);
    uint32_t lines = 0, packed = 0;
    for (uint32_t ix = 0; ix < WORDS; ix += width) {
        int status = exact_row(ys + ix, ix, width);
        lines += status >= 1;
        packed += status >= 2;
    }
    free(ys);
    printf("{\"cell_bits\":%d,\"cells\":%" PRIu32 ",\"bytes\":%" PRIu32
           ",\"line_feasible\":%" PRIu32 ",\"packed_exact\":%" PRIu32
           ",\"words_covered\":%" PRIu32 "}\n", bits, WORDS/width, 4*WORDS/width,
           lines, packed, packed*width);
    return 0;
}
