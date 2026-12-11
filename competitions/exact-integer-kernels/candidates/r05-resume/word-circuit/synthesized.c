/* Generated, exact on |x|<2^-10. Sentinel 0xffffffff outside. */

uint32_t wc_tanh_max_hit_first(uint32_t w)
{
    uint32_t a = (w << 1u);
    if (a < 0x74bcee74u) {
        if (a < 0x744f7476u) {
            return ((w - 0u) - (uint32_t)(a >= 0x73713746u));
        } else {
            if (a < 0x748db9ceu) {
                return (w - 2u);
            } else {
                return (w - 3u);
            }
        }
    } else {
        if (a < 0x75000000u) {
            if (a < 0x74e3cf4cu) {
                return (w - 4u);
            } else {
                return (w - 5u);
            }
        } else {
            return 0xffffffffu;
        }
    }
}

uint32_t wc_tanh_wide_proxy_first(uint32_t w)
{
    uint32_t a = (w << 1u);
    if (a < 0x73713746u) {
        return (w - 0u);
    } else {
        if (a < 0x75000000u) {
            if (a < 0x744f7476u) {
                return (w - 1u);
            } else {
                if (a < 0x74bcee74u) {
                    if (a < 0x748db9ceu) {
                        return (w - 2u);
                    } else {
                        return (w - 3u);
                    }
                } else {
                    if (a < 0x74e3cf4cu) {
                        return (w - 4u);
                    } else {
                        return (w - 5u);
                    }
                }
            }
        } else {
            return 0xffffffffu;
        }
    }
}

uint32_t wc_tanh_ten_instruction_prefix_first(uint32_t w)
{
    uint32_t a = (w << 1u);
    if (a < 0x744f7476u) {
        return ((w - 0u) - (uint32_t)(a >= 0x73713746u));
    } else {
        if (a < 0x748db9ceu) {
            return (w - 2u);
        } else {
            if (a < 0x74e3cf4cu) {
                if (a < 0x74bcee74u) {
                    return (w - 3u);
                } else {
                    return (w - 4u);
                }
            } else {
                if (a < 0x75000000u) {
                    return (w - 5u);
                } else {
                    return 0xffffffffu;
                }
            }
        }
    }
}
