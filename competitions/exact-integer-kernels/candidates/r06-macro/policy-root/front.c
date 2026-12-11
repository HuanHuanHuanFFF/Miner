static uint32_t slow_exp(uint32_t w);

uint32_t eik_exp(uint32_t w) {
  uint32_t x=w<<1;
  if(x-1862270976u<385875968u) {
    return slow_exp(w);
  }
  if(x-0u<1711276032u) {
    return 1065353216u;
  }
  if(x-0u<1862270976u) {
    uint32_t s=(uint32_t)((int32_t)w>>31), e=x>>24;
    uint32_t m=(w&8388607u)|8388608u;
    uint32_t k=127u-e+s, b=(m^s)-s;
    uint32_t a=2u*(uint32_t)((int32_t)b>>k)+1u;
    uint32_t t=b+((a*a)>>(26u-s-k));
    return 1065353216u+(uint32_t)((((int32_t)t>>(k-1u))+1)>>1);
  }
  {
    return x>4278190080u ? (w|4194304u) : (w>>31 ? 0u : 2139095040u);
  }
}

static uint32_t slow_sigmoid(uint32_t w);

uint32_t eik_sigmoid(uint32_t w) {
  uint32_t x=w<<1;
  if(x-1946157056u<301989888u) {
    return slow_sigmoid(w);
  }
  if(x-0u<1728053248u) {
    return 1056964608u;
  }
  if(x-0u<1946157056u) {
    uint32_t s=(uint32_t)((int32_t)w>>31), e=x>>24;
    uint32_t m=(w&8388607u)|8388608u;
    uint32_t k=128u-e+s, t=(m-1u)^s;
    return 1056964608u+(uint32_t)((((int32_t)t>>(k-1u))+1)>>1);
  }
  {
    return x>4278190080u ? (w|4194304u) : (w>>31 ? 0u : 1065353216u);
  }
}

static uint32_t slow_tanh(uint32_t w);

uint32_t eik_tanh(uint32_t w) {
  uint32_t x=w<<1;
  if(x-0u<1929379840u) {
    return w;
  }
  if(x-0u<2197815296u) {
    return slow_tanh(w);
  }
  {
    return x>4278190080u ? (w|4194304u) : ((w&2147483648u)|1065353216u);
  }
}
