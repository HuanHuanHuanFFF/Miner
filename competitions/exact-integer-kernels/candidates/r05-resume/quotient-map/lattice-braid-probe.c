/* Diagnostic: carrier or packed address/phase, NOT a full function. */
uint32_t leaf_sig_pos_carrier(uint32_t x)
{
    uint32_t u = x - 1065353216u;
    uint32_t outside = u > 8388607u;
    if (outside) return 4294967295u;
    uint32_t lin = u * 101u;
    uint32_t v = u >> 13u;
    uint32_t v1 = v + 1u;
    uint32_t off = v1 << 12u;
    uint32_t inner = u - off;
    uint32_t ramp = inner * v;
    uint32_t t0 = ramp >> 12u;
    uint32_t p0 = t0 << 8u;
    uint32_t z0 = lin - p0;
    uint32_t t1 = ramp >> 14u;
    uint32_t p1 = t1 << 8u;
    uint32_t z1 = z0 + p1;
    return z1;
}

uint32_t leaf_sig_pos_braid(uint32_t x)
{
    uint32_t u = x - 1065353216u;
    uint32_t outside = u > 8388607u;
    if (outside) return 4294967295u;
    uint32_t lin = u * 101u;
    uint32_t v = u >> 13u;
    uint32_t v1 = v + 1u;
    uint32_t off = v1 << 12u;
    uint32_t inner = u - off;
    uint32_t ramp = inner * v;
    uint32_t t0 = ramp >> 12u;
    uint32_t p0 = t0 << 8u;
    uint32_t z0 = lin - p0;
    uint32_t t1 = ramp >> 14u;
    uint32_t p1 = t1 << 8u;
    uint32_t z1 = z0 + p1;
    uint32_t address = z1 >> 19u;
    uint32_t phase = z1 & 255u;
    uint32_t skew = phase >> 5u;
    uint32_t braid = address ^ skew;
    uint32_t upper = braid << 8u;
    uint32_t key = upper + phase;
    return key;
}

uint32_t leaf_sig_neg_carrier(uint32_t x)
{
    uint32_t u = x - 3212836864u;
    uint32_t outside = u > 8388607u;
    if (outside) return 4294967295u;
    uint32_t lin = u * 403u;
    uint32_t v = u >> 13u;
    uint32_t v1 = v + 1u;
    uint32_t off = v1 << 12u;
    uint32_t inner = u - off;
    uint32_t ramp = inner * v;
    uint32_t t0 = ramp >> 10u;
    uint32_t p0 = t0 << 8u;
    uint32_t z0 = lin - p0;
    uint32_t t1 = ramp >> 12u;
    uint32_t p1 = t1 << 8u;
    uint32_t z1 = z0 + p1;
    return z1;
}

uint32_t leaf_sig_neg_braid(uint32_t x)
{
    uint32_t u = x - 3212836864u;
    uint32_t outside = u > 8388607u;
    if (outside) return 4294967295u;
    uint32_t lin = u * 403u;
    uint32_t v = u >> 13u;
    uint32_t v1 = v + 1u;
    uint32_t off = v1 << 12u;
    uint32_t inner = u - off;
    uint32_t ramp = inner * v;
    uint32_t t0 = ramp >> 10u;
    uint32_t p0 = t0 << 8u;
    uint32_t z0 = lin - p0;
    uint32_t t1 = ramp >> 12u;
    uint32_t p1 = t1 << 8u;
    uint32_t z1 = z0 + p1;
    uint32_t address = z1 >> 21u;
    uint32_t phase = z1 & 255u;
    uint32_t skew = phase >> 5u;
    uint32_t braid = address ^ skew;
    uint32_t upper = braid << 8u;
    uint32_t key = upper + phase;
    return key;
}

uint32_t leaf_tanh_mag_carrier(uint32_t x)
{
    uint32_t u = x - 1065353216u;
    uint32_t outside = u > 8388607u;
    if (outside) return 4294967295u;
    uint32_t lin = u * 181u;
    uint32_t v = u >> 13u;
    uint32_t v1 = v + 1u;
    uint32_t off = v1 << 12u;
    uint32_t inner = u - off;
    uint32_t ramp = inner * v;
    uint32_t t0 = ramp >> 11u;
    uint32_t p0 = t0 << 8u;
    uint32_t z0 = lin - p0;
    uint32_t t1 = ramp >> 13u;
    uint32_t p1 = t1 << 8u;
    uint32_t z1 = z0 - p1;
    return z1;
}

uint32_t leaf_tanh_mag_braid(uint32_t x)
{
    uint32_t u = x - 1065353216u;
    uint32_t outside = u > 8388607u;
    if (outside) return 4294967295u;
    uint32_t lin = u * 181u;
    uint32_t v = u >> 13u;
    uint32_t v1 = v + 1u;
    uint32_t off = v1 << 12u;
    uint32_t inner = u - off;
    uint32_t ramp = inner * v;
    uint32_t t0 = ramp >> 11u;
    uint32_t p0 = t0 << 8u;
    uint32_t z0 = lin - p0;
    uint32_t t1 = ramp >> 13u;
    uint32_t p1 = t1 << 8u;
    uint32_t z1 = z0 - p1;
    uint32_t address = z1 >> 19u;
    uint32_t phase = z1 & 255u;
    uint32_t skew = phase >> 5u;
    uint32_t braid = address ^ skew;
    uint32_t upper = braid << 8u;
    uint32_t key = upper + phase;
    return key;
}

uint32_t leaf_exp_pos_carrier(uint32_t x)
{
    uint32_t u = x - 1065353216u;
    uint32_t outside = u > 8388607u;
    if (outside) return 4294967295u;
    uint32_t lin = u * 379u;
    uint32_t v = u >> 13u;
    uint32_t v1 = v + 1u;
    uint32_t off = v1 << 12u;
    uint32_t inner = u - off;
    uint32_t ramp = inner * v;
    uint32_t t0 = ramp >> 15u;
    uint32_t p0 = t0 << 8u;
    uint32_t z0 = lin + p0;
    uint32_t t1 = ramp >> 16u;
    uint32_t p1 = t1 << 8u;
    uint32_t z1 = z0 + p1;
    return z1;
}

uint32_t leaf_exp_pos_braid(uint32_t x)
{
    uint32_t u = x - 1065353216u;
    uint32_t outside = u > 8388607u;
    if (outside) return 4294967295u;
    uint32_t lin = u * 379u;
    uint32_t v = u >> 13u;
    uint32_t v1 = v + 1u;
    uint32_t off = v1 << 12u;
    uint32_t inner = u - off;
    uint32_t ramp = inner * v;
    uint32_t t0 = ramp >> 15u;
    uint32_t p0 = t0 << 8u;
    uint32_t z0 = lin + p0;
    uint32_t t1 = ramp >> 16u;
    uint32_t p1 = t1 << 8u;
    uint32_t z1 = z0 + p1;
    uint32_t address = z1 >> 21u;
    uint32_t phase = z1 & 255u;
    uint32_t skew = phase >> 5u;
    uint32_t braid = address ^ skew;
    uint32_t upper = braid << 8u;
    uint32_t key = upper + phase;
    return key;
}

uint32_t leaf_exp_neg_carrier(uint32_t x)
{
    uint32_t u = x - 3212836864u;
    uint32_t outside = u > 8388607u;
    if (outside) return 4294967295u;
    uint32_t lin = u * 347u;
    uint32_t v = u >> 13u;
    uint32_t v1 = v + 1u;
    uint32_t off = v1 << 12u;
    uint32_t inner = u - off;
    uint32_t ramp = inner * v;
    uint32_t t0 = ramp >> 15u;
    uint32_t p0 = t0 << 8u;
    uint32_t z0 = lin - p0;
    uint32_t t1 = ramp >> 16u;
    uint32_t p1 = t1 << 8u;
    uint32_t z1 = z0 - p1;
    return z1;
}

uint32_t leaf_exp_neg_braid(uint32_t x)
{
    uint32_t u = x - 3212836864u;
    uint32_t outside = u > 8388607u;
    if (outside) return 4294967295u;
    uint32_t lin = u * 347u;
    uint32_t v = u >> 13u;
    uint32_t v1 = v + 1u;
    uint32_t off = v1 << 12u;
    uint32_t inner = u - off;
    uint32_t ramp = inner * v;
    uint32_t t0 = ramp >> 15u;
    uint32_t p0 = t0 << 8u;
    uint32_t z0 = lin - p0;
    uint32_t t1 = ramp >> 16u;
    uint32_t p1 = t1 << 8u;
    uint32_t z1 = z0 - p1;
    uint32_t address = z1 >> 21u;
    uint32_t phase = z1 & 255u;
    uint32_t skew = phase >> 5u;
    uint32_t braid = address ^ skew;
    uint32_t upper = braid << 8u;
    uint32_t key = upper + phase;
    return key;
}
