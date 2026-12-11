/* Diagnostic leaf; force-include eik.h. Public names are for native/ISA
 * measurement only. Contract and handoff are documented alongside it.
 */
static inline uint32_t rc_finish(uint32_t low, uint32_t n,
                                 uint32_t dh, uint32_t packed)
{
    uint32_t m = low & 0x007fffffu;
    if (low >= 0x00800000u) m += 0x00800000u;
    m = (m << 1) | 1u;
    uint32_t dl = packed & 0xffffu;
    uint32_t er = packed >> 16;
    uint32_t folded = m*dh + (m>>16)*dl + (((m&65535u)*dl)>>16);
    uint32_t z = (n<<8) - folded;
    uint32_t lo_sign = (z-er-1u)>>31;
    uint32_t hi_sign = (z+er)>>31;
    if (lo_sign != hi_sign) return 0xffffffffu;
    return low + (hi_sign ^ 1u);
}

uint32_t rc_regs(uint32_t lo, uint32_t nl, uint32_t dh, uint32_t meta)
{
    return rc_finish(lo, nl, dh, meta);
}

/* Real C caller layout. p[4] is the upstream certified-hot flag; in the
 * cold case the other four words remain live through the actual handoff.
 * Fixture bits are not table data in the refinement leaf C or LLVM object.
 */
uint32_t rc_entry(const uint32_t p[5])
{
    uint32_t low = p[0];
    uint32_t mode = p[4];
    if (!(mode&1u)) low = rc_finish(low, p[1], p[2], p[3]);
    return low | (mode&0x80000000u);
}
