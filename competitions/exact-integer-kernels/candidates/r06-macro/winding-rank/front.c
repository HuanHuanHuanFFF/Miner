/* Standalone two-argument diagnostic. Injection is the external state,
   not the Q5 payload. All arithmetic is unsigned except the final shift. */
/* TABLES */
uint32_t anchored(uint32_t w,uint32_t g,uint32_t f)
{
    uint32_t base=f==0?102u:f==1?103u:115u;
    uint32_t count=f==0?512u:f==1?496u:256u;
    uint32_t u=(w-(base<<23))>>20;
    uint32_t key=u*2097664u;
    if (key<(count<<20)) {
        uint32_t h=bank[(f?f==1?512u:1008u:0u)+(key>>20)];
        uint32_t p=h*w+g;
        if (!(p&30u)) return 0x80000001u;
        return h+(uint32_t)((int32_t)p>>5);
    }
    uint32_t mag=w<<1;
    if (mag<(base<<24)) return f==2?w:f?0x3f000000u:0x3f800000u;
    if (mag>0xff000000u) return w|0x400000u;
    if (f==2) return (w&0x80000000u)|0x3f800000u;
    return w>>31 ? 0u : f?0x3f800000u:0x7f800000u;
}
