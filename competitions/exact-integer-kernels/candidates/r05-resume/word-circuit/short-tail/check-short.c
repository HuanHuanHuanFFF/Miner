/* Host-only probe/oracle driver. None of the counters is in rewrite.inc. */
#include <stdio.h>

uint32_t p50_tanh(uint32_t);
uint32_t exact_tanh(uint32_t);
uint32_t st_pure(uint32_t, unsigned);
uint32_t st_base(uint32_t, unsigned);
uint32_t st_test_y(uint32_t, unsigned);
extern unsigned long long st_count[2];

#define H (1u << 23)
#define S (1u << 31)

int main(void)
{
    static const unsigned widths[] = {171, 683, 2733, 10949};
    uint32_t counts[4], accept[4], bad[4], unguarded[4], old16[4];
    unsigned long long failures = 0, outside = 0;
    for (unsigned row = 0; row < 4; ++row) {
        uint32_t start = (120u+row)*H;
        unsigned long long before = st_count[0];
        uint32_t take = 0, full = 0, ug = 0, sixteen = 0;
        for (unsigned sign = 0; sign < 2; ++sign)
            for (uint32_t f = 0; f < H; ++f) {
                const uint32_t w = (sign*S) | (start+f);
                const unsigned long long c0 = st_count[0];
                uint32_t ref = p50_tanh(w);
                outside += st_count[0]-c0 != (unsigned)(f < widths[row]);
                if (f < widths[row]) {
                    const uint32_t y = st_test_y(w, row);
                    const uint32_t b = (w & 0xff800000u)-0x01000000u;
                    uint32_t exact = exact_tanh(w);
                    uint32_t hit = ((y-1u) & 127u) >= 6u;
                    uint32_t wrong = (b+(y>>7)) != exact;
                    uint32_t check = (ref != exact) || (st_base(w,row) != exact) ||
                        (st_pure(w,row) != exact) || (hit && (b+((y-1u)>>7) != exact));
                    take += hit;
                    ug += wrong;
                    sixteen += (y & 127u) >= 16u;
                    ++full;
                    if (check && (failures++) < 8)
                        fprintf(stderr, "word %08x exact %08x base %08x new %08x\n",
                                w, exact, ref, st_pure(w,row));
                }
            }
        counts[row] = (uint32_t) (st_count[0]-before);
        accept[row] = take;
        bad[row] = full-take;
        unguarded[row] = ug;
        old16[row] = sixteen;
    }
    printf("{\"walked_caller_input_binades\":%u,\"live_calls_by_exponent\":[%u,%u,%u,%u],"
           "\"dead_calls\":%llu,\"unlisted_caller_counts\":%llu,"
           "\"direct_by_exponent\":[%u,%u,%u,%u],\"unresolved_by_exponent\":[%u,%u,%u,%u],"
           "\"ungated_estimate_wrong\":[%u,%u,%u,%u],\"hypothetical_phase_ge_16_count\":[%u,%u,%u,%u],"
           "\"mismatches\":%llu}\n",
           8u*H, counts[0], counts[1], counts[2], counts[3], st_count[1], outside,
           accept[0], accept[1], accept[2], accept[3], bad[0], bad[1], bad[2], bad[3],
           unguarded[0], unguarded[1], unguarded[2], unguarded[3],
           old16[0], old16[1], old16[2], old16[3], failures);
    return failures || outside || st_count[1];
}
