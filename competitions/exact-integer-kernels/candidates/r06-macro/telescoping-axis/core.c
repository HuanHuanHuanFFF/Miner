struct row { uint32_t A,B,H; };
/* TABLE */
static uint32_t axis(uint32_t w)
{
    uint32_t z=w-0xbd000000u;
    if (z>=0x2000000u) return 0;
    const struct row *r=bank+(z>>17);
    int32_t t=(int32_t)(z&131071u)-65536;
    int32_t u=(int32_t)(r->A*w+r->B);
    int32_t p=u-(((u>>16)*t)>>(13u-(z>>23)));
    if (!(p&0xfc00)) return 0;
    return r->H+(uint32_t)(p>>16);
}
