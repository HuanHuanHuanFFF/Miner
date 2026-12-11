/* Exact-latent projection-only proof harness; this is not an acceleration
 * measurement. The small exponents are the table chart or verified seam. */
uint32_t ol_positive(uint32_t u, uint32_t k)
{
    (void)k;
    return 0x3f800000u - ((u+256u)>>9);
}

uint32_t ol_negative(uint32_t u, uint32_t k)
{
    return ((k+116u)<<23) + ((u+(1u<<(k-1u)))>>k);
}

uint32_t ol_tanhmag(uint32_t u, uint32_t k)
{
    return ((k+117u)<<23) + (((0u-u)+(1u<<(k-1u)))>>k);
}
