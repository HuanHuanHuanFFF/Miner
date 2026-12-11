/* Research entry: zero is MISS. Multiplication produces the fine phase too. */
@TABLES@

uint32_t eik_exp(uint32_t w)
{
    uint32_t j = (w - 0xbf800000u) >> @B@;
    if (j >= (1u << (23 - @B@)))
        return 0;

    uint32_t d = pp_row[j].pack;
    uint32_t t = d + pp_warp[(w >> 4) & @WMASK@u] - (w << @F@);
    uint32_t p = (d >> 16) * t;
    if (((p - @GUARD@u) << @GS@) >= @CUT@u)
        return 0;
    return pp_row[j].base + (p >> @Q@);
}
