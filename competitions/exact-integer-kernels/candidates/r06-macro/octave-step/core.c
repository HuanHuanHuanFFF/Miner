struct cell { uint32_t H,B; };
/* TABLE */

static uint32_t octave(uint32_t w)
{
    uint32_t z=(w&0x7fffffffu)-0x3f800000u;
    if (z>=0x02800000u) return 0;
    uint32_t X=((w&0x7fffffu)|0x800000u)<<(z>>23);
    uint32_t mask=0u-(w>>31);
    uint32_t u=(((X>>12)*47274u+33554432u)>>26);
    uint32_t k=(u^mask)-mask;
    int32_t r=(int32_t)((X-u*5814540u)^mask);
    int32_t h=(int32_t)(1047u*k+(mask&65536u)-32768u);
    const struct cell *row=bank+((r>>16)+45);
    int32_t t=(int32_t)(r&65535)-32768;
    int32_t A=(int16_t)row->H;
    int32_t m=A*t;
    int32_t v=((int32_t)(uint8_t)row->B+(m>>16))*t;
    uint32_t p=row->B+(uint32_t)m+(uint32_t)((v+((A*h)>>8))>>8);
    if (!(p&0x3800u)) return 0;
    return row->H+(k<<23)+(p>>14);
}
