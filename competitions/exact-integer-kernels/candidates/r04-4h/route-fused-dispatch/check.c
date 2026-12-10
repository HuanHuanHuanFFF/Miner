/* Host differential for the branch-fusion probe; not a complete official gate. */
#include <inttypes.h>
#include <stdio.h>

uint32_t parent_sigmoid(uint32_t);
uint32_t parent_tanh(uint32_t);
uint32_t parent_exp(uint32_t);

static int check(uint32_t w)
{
    uint32_t err = (parent_sigmoid(w) != eik_sigmoid(w))
                 | ((parent_tanh(w) != eik_tanh(w)) << 1)
                 | ((parent_exp(w) != eik_exp(w)) << 2);
    if (err) fprintf(stderr, "mismatch %08" PRIx32 " mask %" PRIu32 "\n", w, err);
    return err != 0;
}

int main(void)
{
    uint32_t xs = 0x5169c2ffu;
    const uint32_t edges[] = {0, 1, 0x007fffffu, 0x00800000u, 0x33800000u,
        0x34000000u, 0x39800000u, 0x39b89800u, 0x39b89ba3u, 0x3a000000u,
        0x41000000u, 0x7f800000u, 0x7fc00000u, 0x7fffffffu};
    uint32_t count = 0;
    for (size_t i = 0; i < sizeof edges / sizeof edges[0]; ++i) {
        for (uint32_t sign = 0; sign < 2; ++sign) {
            for (uint32_t n = 0; n <= 1024; ++n) {
                uint32_t v = (sign << 31) | edges[i];
                if (check(v + n) || check(v - n)) return 1;
                count += 2;
            }
        }
    }
    for (uint32_t n = 0; n < 262144u; ++n) {
        xs ^= xs << 13;
        xs ^= xs >> 17;
        xs ^= xs << 5;
        if (check(xs)) return 1;
        ++count;
    }
    printf("{\"words\":%" PRIu32 ",\"outputs\":%" PRIu32 ",\"mismatch\":0}\n", count, 3 * count);
    return 0;
}
