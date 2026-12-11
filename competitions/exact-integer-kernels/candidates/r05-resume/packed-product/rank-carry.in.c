/* Exact on |x| in [3.125,4), unsigned 0 denotes outside only.
 * rank_carry.py certifies each inverse threshold and its packed digit. */
@TABLES@

uint32_t eik_tanh(uint32_t w)
{
    uint32_t a = w & 0x7fffffffu;
    uint32_t u = a - 0x40480000u;
    if (u >= 0x00380000u)
        return 0;
    uint32_t dispatch = rc_dispatch[u >> @INDEX_SHIFT@];
@ROW_SELECT@
    uint32_t c = rc_rows[g].from;
    uint32_t b = rc_rows[g].meta;
    uint32_t p = (u - (c & 0x007fffffu)) * (uint32_t)(uint16_t)b;
    uint32_t k = ((p >> 20) ^ 2048u) - 2048u;
    uint32_t i = (b >> 16) + k;
    uint32_t j = i + g;
    uint32_t digit = (rc_digits[j >> 3] >> ((j & 7u) << 2)) & 15u;
    uint32_t left = ((~p) & 0x000fffffu) >> (c >> 27);
    return (@OUTPUT_BASE@u + i + (left < digit)) | (w & 0x80000000u);
}
