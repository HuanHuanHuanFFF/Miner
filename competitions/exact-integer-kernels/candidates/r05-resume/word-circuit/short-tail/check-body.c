/* Native C differential for the isolated two-multiply body. */
#include <stdio.h>

uint32_t st_body(uint32_t);
uint32_t st_old_body(uint32_t);
uint32_t p0_tanh(uint32_t);
uint32_t p1_tanh(uint32_t);
uint32_t exact_tanh(uint32_t);

int main(int argc, char **argv)
{
    const unsigned full = argc > 1 && argv[1][0] == 'f';
    unsigned counts[2] = {0,0}, legacy[2] = {0,0};
    unsigned overlap[2] = {0,0}, disagree[2] = {0,0};
    unsigned new_only[2] = {0,0};
    unsigned exact_n[2] = {0,0}, sampled_misses[2] = {0,0};
    unsigned out_matches = 0;
    static const uint32_t outside[] = {0u, 0x80000000u, 0x3f7fffffu, 0xbf7fffffu, 0x40000000u,
                0xc0000000u, 0x7f800001u, 0xffc00001u, 0x7f800000u, 0xff800000u, 0xffffffffu};
    for (unsigned i = 0; i < sizeof outside/sizeof *outside; ++i)
        out_matches += st_body(outside[i]) == 0u && st_old_body(outside[i]) == 0u;
    if (out_matches != sizeof outside/sizeof *outside)
        return 1;
    for (unsigned s = 0; s < 2; ++s)
        for (uint32_t p = 0x3f800000u; p < 0x40000000u; ++p) {
            uint32_t w = (s << 31) | p;
            uint32_t y = st_body(w), z = st_old_body(w), ref = p0_tanh(w), more = p1_tanh(w);
            unsigned hit = y > 1u, was = z > 1u;
            unsigned pick = (p & 0x1fffu) <= 1u || (p & 0x1fffu) == 0x1fffu;
            unsigned bad = (!y || !z || ref != more || (hit && y != ref) ||
                            (was && z != ref));
            counts[s] += hit;
            legacy[s] += was;
            overlap[s] += hit && was;
            new_only[s] += hit && !was;
            if ((hit && full) || pick) {
                uint32_t exact = exact_tanh(w);
                ++exact_n[s];
                sampled_misses[s] += !hit;
                bad |= ref != exact || (hit && y != exact) || (was && z != exact);
            }
            if (bad && disagree[s]++ < 4u)
                fprintf(stderr, "%08x %08x %08x %08x %08x\n", w, y, z, ref, more);
        }
    printf("{\"words_per_sign\":8388608,\"new_hit\":[%u,%u],\"old_hit\":[%u,%u],"
           "\"both_hit\":[%u,%u],\"new_only\":[%u,%u],\"exact_checks\":[%u,%u],"
           "\"exact_miss_samples\":[%u,%u],\"out_of_domain_sentinels\":%u,"
           "\"mismatches\":[%u,%u]}\n", counts[0],counts[1],legacy[0],legacy[1],
           overlap[0],overlap[1],new_only[0],new_only[1],exact_n[0],exact_n[1],
           sampled_misses[0],sampled_misses[1],out_matches,disagree[0],disagree[1]);
    return (disagree[0] || disagree[1]);
}
