/* Instruction-screen fragments only, not whole entry functions.
 * q is an already range-reduced unsigned Q32 argument from the diagnostic
 * domain. Binade extraction, argument reduction and correction lookup are
 * intentionally absent, so costs are optimistic. */
static uint32_t eik_r03_round_mul(uint32_t a, uint32_t q)
{
    return (uint32_t)(((uint64_t)a*q+0x80000000u)>>32);
}

uint32_t screen_canonical5(uint32_t q)
{
    uint32_t a=8133612u;
    a=eik_r03_round_mul(a,q)+38438198u;
    a=eik_r03_round_mul(a,q)+239918321u;
    a=eik_r03_round_mul(a,q)+1031401256u;
    a=eik_r03_round_mul(a,q)+2977075864u;
    a=eik_r03_round_mul(a,q);
    return a-437u;
}

uint32_t screen_canonical7(uint32_t q)
{
    uint32_t a=92955u;
    a=eik_r03_round_mul(a,q)+614290u;
    a=eik_r03_round_mul(a,q)+5767874u;
    a=eik_r03_round_mul(a,q)+41289948u;
    a=eik_r03_round_mul(a,q)+238393370u;
    a=eik_r03_round_mul(a,q)+1031764358u;
    a=eik_r03_round_mul(a,q)+2977044502u;
    return eik_r03_round_mul(a,q);
}
