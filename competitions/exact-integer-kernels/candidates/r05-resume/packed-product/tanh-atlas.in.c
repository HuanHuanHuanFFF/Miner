/* Experimental tanh kernel: zero means MISS, not an out-of-domain result.
 * Each row has a packed multiplier/phase and a signed 24-bit base. The
 * otherwise unused high byte of the base is part of the common warp atlas. */
@TABLE@

uint32_t eik_tanh(uint32_t w)
{
    uint32_t j = (w - 0x3f000000u) >> 12;
    if (j >= 2048u)
        return 0;
    uint32_t d = tanh_atlas[j].op;
    uint32_t k = ((d >> 6) & 768u) | ((w >> 4) & 255u);
    uint32_t g = tanh_atlas[k].tail >> 24;
    uint32_t s = ((d >> 16) ^ 32768u) - 32768u;
    uint32_t p = s * (d + (w << 5) - g);
    if (((p - 0x14000u) << 12) >= 0xd8000000u)
        return 0;
    return w + (tanh_atlas[j].tail | 0xff000000u) + (p >> 20);
}
