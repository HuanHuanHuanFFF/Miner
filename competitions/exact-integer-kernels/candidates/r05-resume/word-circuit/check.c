/* Host verifier, not part of a submission. */
#include <stdio.h>
#include <stdlib.h>

uint32_t wc_tanh_pair(uint32_t);
uint32_t wc_tanh_tree(uint32_t);
uint32_t wc_tanh_reassoc(uint32_t);
uint32_t wc_sigmoid_mirror(uint32_t);
uint32_t wc_sigmoid_unsigned(uint32_t);
uint32_t ref_tanh(uint32_t);
uint32_t ref_sigmoid(uint32_t);
#ifdef WC_SYNTH_CHECK
uint32_t wc_tanh_max_hit_first(uint32_t);
uint32_t wc_tanh_wide_proxy_first(uint32_t);
uint32_t wc_tanh_ten_instruction_prefix_first(uint32_t);
#endif

#define H (1u << 23)
#define S (1u << 31)
#define MISS 0xffffffffu
#define PAIR_END 0x3a27ba3bu
#define TAN_END 0x3a800000u
#define SIG_END 0x3a000000u

static unsigned long long calls[2], accepts[8], misses[8], mismatches;

static void compare(unsigned which, uint32_t w, uint32_t got, uint32_t want)
{
    if (want == MISS)
        ++misses[which];
    else
        ++accepts[which];
    if (got != want) {
        if (mismatches < 8)
            fprintf(stderr, "%u word %08x got %08x expected %08x\n", which, w, got, want);
        ++mismatches;
    }
}

static void tan(uint32_t w)
{
    uint32_t a = w & (S-1u), y = MISS;
    if (a < TAN_END) {
        ++calls[0];
        y = ref_tanh(w);
    }
    compare(0, w, wc_tanh_pair(w), a < PAIR_END ? y : MISS);
    compare(1, w, wc_tanh_tree(w), y);
    compare(2, w, wc_tanh_reassoc(w), y);
#ifdef WC_SYNTH_CHECK
    compare(5, w, wc_tanh_max_hit_first(w), y);
    compare(6, w, wc_tanh_wide_proxy_first(w), y);
    compare(7, w, wc_tanh_ten_instruction_prefix_first(w), y);
#endif
}

static void sig(uint32_t w)
{
    uint32_t a = w & (S-1u), y = MISS;
    if (a < SIG_END) {
        ++calls[1];
        y = ref_sigmoid(w);
    }
    compare(3, w, wc_sigmoid_mirror(w), y);
    compare(4, w, wc_sigmoid_unsigned(w), y);
}

static void grid(void)
{
    static const uint32_t k[] = {0, 1, H/4-1, H/4, H/2, 3*H/4, H-2, H-1};
    for (unsigned s = 0; s <= 1; ++s)
        for (unsigned e = 0; e < 256; ++e)
            for (unsigned j = 0; j < sizeof k/sizeof *k; ++j) {
                uint32_t w = (s << 31) | (e << 23) | k[j];
                tan(w);
                sig(w);
            }
}

static void exact_tanh_grid(void)
{
    static const uint32_t thresholds[] = {
        0x39b89ba3u, 0x3a27ba3bu, 0x3a46dce7u, 0x3a5e773au, 0x3a71e7a6u,
        0x3a000000u, 0x3a800000u
    };
    for (unsigned s = 0; s <= 1; ++s) {
        for (uint32_t w = 115*H; w < TAN_END; w += 4096) {
            tan((s << 31) | w);
            tan((s << 31) | (w + 1379));
            tan((s << 31) | (w + 4095));
        }
        for (unsigned i = 0; i < sizeof thresholds/sizeof *thresholds; ++i)
            for (uint32_t w = thresholds[i]-4; w <= thresholds[i]+4; ++w)
                tan((s << 31) | w);
    }
}

static void exact_sigmoid_grid(void)
{
    for (unsigned s = 0; s <= 1; ++s) {
        for (unsigned e = 103; e <= 115; ++e) {
            // Ordered input words nearest all LINEAR midpoints, independently
            // of the circuit. Check both sides in case curvature moves a cut.
            uint32_t l = 1u << (127-e-s);
            for (uint32_t m = l; m < 2*H; m += 2*l)
                if (m >= H)
                    for (uint32_t n = m-2; n <= m+2; ++n)
                        sig((s << 31) | (e*H + n-H));
            for (uint32_t f = 0; f < H; f += 32768) {
                sig((s << 31) | (e*H + f + 13));
                sig((s << 31) | (e*H + f + 21973));
            }
        }
    }
}

int main(int argc, char **argv)
{
    grid();
    exact_tanh_grid();
    exact_sigmoid_grid();
    if (argc > 1 && argv[1][0] == 'f') {
        for (unsigned s = 0; s <= 1; ++s) {
            for (uint32_t w = 115*H; w < TAN_END; ++w)
                tan((s << 31) | w);
            for (uint32_t w = 103*H; w < SIG_END; ++w)
                sig((s << 31) | w);
        }
    }
#ifdef WC_SYNTH_CHECK
    const unsigned n = 8;
#else
    const unsigned n = 5;
#endif
    printf("{\"reference_calls\":[%llu,%llu],\"accepts\":[", calls[0], calls[1]);
    for (unsigned i = 0; i < n; ++i)
        printf("%s%llu", i ? "," : "", accepts[i]);
    printf("],\"sentinel_checks\":[");
    for (unsigned i = 0; i < n; ++i)
        printf("%s%llu", i ? "," : "", misses[i]);
    printf("],\"mismatches\":%llu}\n", mismatches);
    return mismatches != 0;
}
