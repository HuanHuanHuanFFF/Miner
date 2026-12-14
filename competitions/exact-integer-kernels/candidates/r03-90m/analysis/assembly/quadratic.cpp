using U=unsigned int;
struct Row{U value,slope,curve;}; extern const Row rows[512];
extern "C" U exp_cell_quadratic(U w){
 U o=w-0xbf800000u; if(o>=0x01000000u)return 0;
 const Row &r=rows[o>>15]; U p=r.slope; if(!p)return 0;
 U t=o&0x7fffu; U s=(p&0x01ffffffu)-((r.curve*t)>>15);
 U d=(s>>15)*t+(((s&0x7fffu)*t)>>15); U f=r.value-d+128u;
 if(((f+14u)&255u)<=28u)return 0;
 return ((p>>25)<<23)+(f>>8);
}