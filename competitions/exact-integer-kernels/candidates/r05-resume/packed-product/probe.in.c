/* Research entry: zero is MISS, not an exp result outside the tested domain.
 * The regular EIK build force-includes eik.h. See generate.py for all constants. */
@TABLES@

uint32_t eik_exp(uint32_t w)
{
    uint32_t j = (w - 0xbf800000u) >> 13;
    if (j >= 1024u)
        return 0;

    uint32_t c = pp_row[j].pack;
    uint32_t t = (w << 5) - pp_warp[(w >> 4) & 511u];
    uint32_t a = w + (w >> 1);
    uint32_t p = c + (a << 20) - (uint32_t)(uint16_t)c * t;
    if (((p - 0x24000u) << 12) >= 0xb8000000u)
        return 0;
    return pp_row[j].base - a + (p >> 20);
}
