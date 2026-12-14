using U=unsigned int;extern const U A[4096],P[4096];
extern "C" U fusedu(U w){
 U o=w-0xbf800000u;if(o>=0x01000000u)return 0;U i=o>>12,a=A[i];if(!a)return 0;U p=P[i],t=o&4095u;
 U s=13u+((p>>25)&3u),k=16u+((p>>20)&31u);
 U v=a-((t*k)<<(4u+(s<15u)))+((t*(t+(p&0xfffffu)))>>s);
 U r=9u<<(p>>30);if(((v+128u+r)&255u)<=2u*r)return 0;
 return ((120u+((p>>27)&7u))<<23)+(v>>8)+((v&255u)>128u);
}