/* Declared interval only; EXP_OUTSIDE is not a numeric result.
 * One carry in the original input-word lattice produces the rounded output.
 * There are no midpoint guards within the interval. */
static inline uint32_t tiny_exp_carry(uint32_t w)
{
    uint32_t v = (w & 0x7fffffffu) - EXP_ABS_FIRST;
    if (v >= EXP_SPAN) return EXP_OUTSIDE;
    uint32_t u = (v ^ (0u - (w >> 31))) + EXP_SPAN;
    return EXP_OUT_BASE + ((u + exp_rows[u >> EXP_SHIFT]) >> EXP_SHIFT);
}
