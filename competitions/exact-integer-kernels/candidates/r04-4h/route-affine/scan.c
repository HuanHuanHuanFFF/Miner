/* Offline, exact integer spectrum census. Input: uint32 little-endian parent output words. */
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static uint32_t y[1u << 16];
static int32_t walsh[1u << 16];

static unsigned scan_cell(uint32_t start, unsigned k)
{
    unsigned n = 1u << k, ones = 0, rank = 0, support = 0;
    unsigned seen = n, basis[16] = {0}, affine = 0, projection = 0;
    for (unsigned i = 0; i < n; ++i)
        ones += y[i] & 1;
    if (ones & 1) {
        /* For k >= 2, odd weight rules out every nonzero linear structure. */
        rank = k;
        support = n - 1;
    } else if (ones && ones != n) {
        for (unsigned i = 0; i < n; ++i)
            walsh[i] = 1 - 2 * (int32_t)(y[i] & 1);
        for (unsigned h = 1; h < n; h *= 2)
            for (unsigned i = 0; i < n; i += h * 2)
                for (unsigned j = i; j < i + h; ++j) {
                    int32_t a = walsh[j], b = walsh[j + h];
                    walsh[j] = a + b;
                    walsh[j + h] = a - b;
                }
        for (unsigned u = 0; u < n; ++u) {
            if (!walsh[u])
                continue;
            support |= u;
            if (seen == n)
                seen = u;
            unsigned v = u ^ seen;
            while (v) {
                unsigned bit = (unsigned)__builtin_ctz(v);
                if (!basis[bit]) {
                    basis[bit] = v;
                    ++rank;
                    break;
                }
                v ^= basis[bit];
            }
            if (rank == k) {
                support = n - 1;
                break;
            }
        }
    }
    if (!rank) {
        /* Whole-word affine test; projection additionally forbids overlap. */
        uint32_t used = 0, prefix[16], z = y[0];
        affine = projection = 1;
        for (unsigned b = 0; b < k; ++b) {
            uint32_t a = y[0] ^ y[1u << b];
            if (used & a)
                projection = 0;
            used |= a;
            prefix[b] = a ^ (b ? prefix[b-1] : 0);
        }
        for (unsigned i = 1; i < n; ++i) {
            z ^= prefix[__builtin_ctz(i)];
            if (z != y[i]) {
                affine = projection = 0;
                break;
            }
        }
    }
    return printf("%08" PRIx32 ",%u,%u,%04x,%u,%u,%u\n",
                  start, k, rank, support, ones, affine, projection) < 0;
}

int main(int argc, char **argv)
{
    if (argc != 4)
        return 2;
    unsigned k = (unsigned)strtoul(argv[1], 0, 10);
    uint32_t w = (uint32_t)strtoul(argv[2], 0, 16);
    if (k < 2 || k > 16 || (w & ((1u << k) - 1)))
        return 2;
    FILE *f = fopen(argv[3], "rb");
    if (!f)
        return 3;
    puts("word,k,lsb_hash_rank,lsb_dependencies,lsb_ones,word_affine,word_projection");
    unsigned n = 1u << k;
    for (size_t got; (got = fread(y, sizeof y[0], n, f)); w += n) {
        if (got != n || scan_cell(w, k))
            return 4;
    }
    return ferror(f) || fclose(f) || fflush(stdout);
}
