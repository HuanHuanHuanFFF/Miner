#include <stdint.h>

extern const uint32_t output_log[1024];

uint32_t exp_with_prefix(uint32_t w, uint32_t prefix)
{
    uint32_t mag = w & 2147483647u;
    uint32_t off = mag - 1023410176u;
    uint32_t outside = off >= 67108864u;
    if (outside) return 0u;
    uint32_t e = off >> 23u;
    uint32_t shift = e + 3u;
    uint32_t man = off & 8388607u;
    uint32_t sig = man | 8388608u;
    uint32_t xmag = sig << shift;
    uint32_t sm = ((w ^ 0x80000000u) >> 31u) - (0x80000000u >> 31u);
    uint32_t sign_x = xmag ^ sm;
    uint32_t x = sign_x - sm;
    uint32_t eb = prefix >> 10u;
    uint32_t n = eb - 127u;
    uint32_t j = prefix & 1023u;
    uint32_t log_j = output_log[j];
    uint32_t n_log = n * 1488522236u;
    uint32_t to_binade = x - n_log;
    uint32_t offset = to_binade - log_j;
    uint32_t r = offset + 2u;
    uint32_t short_r = r >> 6u;
    uint32_t square = short_r * short_r;
    uint32_t second = square >> 20u;
    uint32_t exp0 = r + second;
    uint32_t exp_hi = exp0 + 2u;
    uint32_t y0_grid = j | 1024u;
    uint32_t prod = y0_grid * exp_hi;
    uint32_t upper = prod + 131072u;
    uint32_t phase_bits = upper & 245760u;
    uint32_t uncertain = phase_bits == 0u;
    if (uncertain) return 1u;
    uint32_t word_anchor = prefix << 13u;
    uint32_t local_rank = upper >> 18u;
    uint32_t answer = word_anchor + local_rank;
    return answer;
}
