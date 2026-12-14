/* Fully integer canonical transform plus a value-dependent correction table.
 * Restricted to -4 < x <= -1; table zero means defer to the public parent.
 * Generated table is the complete-domain census for this exact arithmetic. */
static uint32_t eik_r03_cm(uint32_t a,uint32_t q)
{
    return (uint32_t)(((uint64_t)a*q+0x80000000u)>>32);
}

static uint32_t eik_r03_canonical_lookup(uint32_t word)
{
    uint32_t offset=word-0xbf800000u;
    if (offset>=0x01000000u) return 0;
    uint32_t e=offset>>23;
    uint32_t m=(word&0x7fffffu)|0x800000u;
    uint64_t product=(uint64_t)m*EIK_R03_INV_LN2_Q39;
    uint32_t shift=30u-e;
    uint64_t magnitude=(product+((uint64_t)1u<<(shift-1u)))>>shift;
    uint32_t q=0u-(uint32_t)magnitude;
    uint32_t bias=127u-(uint32_t)(magnitude>>32)-(q!=0);
    uint32_t a=8133612u;
    a=eik_r03_cm(a,q)+38438198u;
    a=eik_r03_cm(a,q)+239918321u;
    a=eik_r03_cm(a,q)+1031401256u;
    a=eik_r03_cm(a,q)+2977075864u;
    a=eik_r03_cm(a,q);
    uint32_t key=((q>>16)&0xffc0u)|(((a-437u)&511u)>>3);
    uint32_t code=(eik_r03_canonical_table[key>>4]>>((key&15u)*2u))&3u;
    if (!code) return 0;
    uint32_t predicted=(uint32_t)(((uint64_t)a-181u)>>9);
    return (bias<<23)+predicted+code-2u;
}
