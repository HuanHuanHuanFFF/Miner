static const uint32_t bank[6][5] = {
    {1059339166u, 13589478u, 4294830871u, 8982952u, 232183u},
    {0u, 0u, 0u, 0u, 0u},
    {0u, 0u, 0u, 0u, 0u},
    {0u, 0u, 0u, 0u, 0u},
    {0u, 0u, 0u, 0u, 0u},
    {1065037382u, 11322908u, 4294814253u, 966451u, 845346u},
};

uint32_t flat_sigmoid(uint32_t w) {
    uint32_t u=w - 1058340864u;
    uint32_t too_far=u >= 8192u;
    if (too_far) return 0u;
    uint32_t inner0=4294830871u * u;
    uint32_t inner=inner0 + 8982952u;
    uint32_t stair=((inner^2147483648u)>>25u)-(2147483648u>>25u);
    uint32_t slope=482278u + stair;
    uint32_t prod=u * slope;
    uint32_t phase=prod + 232183u;
    uint32_t R=phase >> 21u;
    uint32_t return0=1059339166u + R;
    return return0;
}


uint32_t bank_sigmoid(uint32_t w) {
    uint32_t d=w - 1058340864u;
    uint32_t region=d >> 23u;
    uint32_t wrong_region=region >= 3u;
    if (wrong_region) return 0u;
    uint32_t u=d & 8388607u;
    uint32_t idx=region + 0u;
    uint32_t too_far=u >= 8192u;
    if (too_far) return 0u;
    uint32_t tag=bank[idx][1];
    uint32_t absent=tag == 0u;
    if (absent) return 0u;
    uint32_t A=tag & 524287u;
    uint32_t base=bank[idx][0];
    uint32_t C=bank[idx][2];
    uint32_t D=bank[idx][3];
    uint32_t p=bank[idx][4];
    uint32_t s=tag >> 19u;
    uint32_t inner0=C * u;
    uint32_t inner=inner0 + D;
    uint32_t stair=((inner^2147483648u)>>s)-(2147483648u>>s);
    uint32_t slope=A + stair;
    uint32_t prod=u * slope;
    uint32_t phase=prod + p;
    uint32_t R=phase >> 21u;
    uint32_t return0=base + R;
    return return0;
}


uint32_t flat_tanh(uint32_t w) {
    uint32_t m=w & 2147483647u;
    uint32_t u=m - 1075118080u;
    uint32_t too_far=u >= 8192u;
    if (too_far) return 0u;
    uint32_t inner0=4294814253u * u;
    uint32_t inner=inner0 + 966451u;
    uint32_t stair=((inner^2147483648u)>>21u)-(2147483648u>>21u);
    uint32_t slope=312860u + stair;
    uint32_t prod=u * slope;
    uint32_t phase=prod + 845346u;
    uint32_t R=phase >> 21u;
    uint32_t return0=1065037382u + R;
    uint32_t sign=w & 2147483648u;
    uint32_t return_sign=return0 | sign;
    return return_sign;
}


uint32_t bank_tanh(uint32_t w) {
    uint32_t m=w & 2147483647u;
    uint32_t d=m - 1058340864u;
    uint32_t region=d >> 23u;
    uint32_t wrong_region=region >= 3u;
    if (wrong_region) return 0u;
    uint32_t u=d & 8388607u;
    uint32_t idx=region + 3u;
    uint32_t too_far=u >= 8192u;
    if (too_far) return 0u;
    uint32_t tag=bank[idx][1];
    uint32_t absent=tag == 0u;
    if (absent) return 0u;
    uint32_t A=tag & 524287u;
    uint32_t base=bank[idx][0];
    uint32_t C=bank[idx][2];
    uint32_t D=bank[idx][3];
    uint32_t p=bank[idx][4];
    uint32_t s=tag >> 19u;
    uint32_t inner0=C * u;
    uint32_t inner=inner0 + D;
    uint32_t stair=((inner^2147483648u)>>s)-(2147483648u>>s);
    uint32_t slope=A + stair;
    uint32_t prod=u * slope;
    uint32_t phase=prod + p;
    uint32_t R=phase >> 21u;
    uint32_t return0=base + R;
    uint32_t sign=w & 2147483648u;
    uint32_t return_sign=return0 | sign;
    return return_sign;
}


uint32_t integral_2mul_unsafe(uint32_t w) {
    uint32_t u=w - 3227914240u;
    uint32_t too_far=u >= 4096u;
    if (too_far) return 0u;
    uint32_t bias_u=u + 32u;
    uint32_t window=bias_u >> 6u;
    uint32_t q1=window + 1u;
    uint32_t subwin=q1 << 5u;
    uint32_t integrand=bias_u - subwin;
    uint32_t G=window * integrand;
    uint32_t ramp=921680u * u;
    uint32_t phase=ramp + 178847u;
    uint32_t curvature=G << 4u;
    uint32_t num=phase - curvature;
    uint32_t rank=num >> 18u;
    uint32_t answer=1021379834u - rank;
    return answer;
}


uint32_t integral_exact(uint32_t w) {
    uint32_t u=w - 3227914240u;
    uint32_t too_far=u >= 4096u;
    if (too_far) return 0u;
    uint32_t bias_u=u + 32u;
    uint32_t window=bias_u >> 6u;
    uint32_t q1=window + 1u;
    uint32_t subwin=q1 << 5u;
    uint32_t integrand=bias_u - subwin;
    uint32_t G=window * integrand;
    uint32_t lb=57573u * u;
    uint32_t hb=33811u * u;
    uint32_t b1_to_low=hb << 16u;
    uint32_t b1low=lb + b1_to_low;
    uint32_t wrapb=b1low < lb;
    uint32_t cb=wrapb;
    uint32_t bhi0=hb >> 16u;
    uint32_t bhi=bhi0 + cb;
    uint32_t witha=b1low + 2930239461u;
    uint32_t wrapa=witha < b1low;
    uint32_t ah=wrapa;
    uint32_t linear_hi=bhi + ah;
    uint32_t gl=G & 65535u;
    uint32_t gh=G >> 16u;
    uint32_t ca=33704u * gl;
    uint32_t ca1=33704u * gh;
    uint32_t ca2=3u * gl;
    uint32_t ca3=3u * gh;
    uint32_t carry_ca=ca >> 16u;
    uint32_t camp=carry_ca + ca1;
    uint32_t casum=camp + ca2;
    uint32_t c_inter_hi=casum >> 16u;
    uint32_t full_c_hi=c_inter_hi + ca3;
    uint32_t ca_l0=ca & 65535u;
    uint32_t ca_l1=casum << 16u;
    uint32_t curvature_low=ca_l0 | ca_l1;
    uint32_t borrow1=witha < curvature_low;
    uint32_t borrow_bit=borrow1;
    uint32_t res_hi0=linear_hi - full_c_hi;
    uint32_t res_hi=res_hi0 - borrow_bit;
    uint32_t coarse=3u * u;
    uint32_t rank=coarse + res_hi;
    uint32_t answer=1021379834u - rank;
    return answer;
}

