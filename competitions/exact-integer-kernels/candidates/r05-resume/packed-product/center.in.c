/* Research entry: zero is MISS. One center word per row supplies both
 * a rounded base and its derivative, with the low byte acting as phase. */
@TABLES@

uint32_t eik_exp(uint32_t w)
{
    uint32_t j = (w - 0xbf800000u) >> @B@;
    if (j >= (1u << (23 - @B@)))
        return 0;

    uint32_t m = pp_center[j];
    uint32_t r = (~w) & @MASK@u;
    uint32_t t = (r << @F@) + pp_warp[r >> 4];
    uint32_t s = (m + 0x8000u) >> 16;
    uint32_t p = ((m & 255u) << @PS@) + s * t;
    if (((p - @GUARD@u) << @GS@) >= @CUT@u)
        return 0;
    return 0x3e000000u + ((m ^ (m << 31)) >> 8) + (p >> @Q@);
}
