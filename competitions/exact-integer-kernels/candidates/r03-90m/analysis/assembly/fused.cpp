using U=unsigned int; using I=int; extern const U data[4096]; extern const unsigned short metadata[4096];
extern "C" U fused(U w){
 U o=w-0xbf800000u;if(o>=0x01000000u)return 0;
 U row=o>>12,a=data[row];if(!a)return 0;
 U m=metadata[row],e=o>>23; I t=(I)(o&4095)-2048;U h=a>=0xc0000000u,s=16u-2u*e-h;
 U k=(a>>29)+((a&0x1fffffffu)>=0x10000000u);I d=(I)(a>>(7u+e+h))-(I)(k<<(22u-e-h));
 I u=t-d;U p=(U)t*(U)u;U n=(((U)(t^u))>>31)&(p!=0);I c=(I)(p>>s)-(I)(n<<(32u-s));
 U v=a-(((U)t*k)<<(6u+e))+(U)c;U r=m>>8;if(((v+128u+r)&255u)<=2u*r)return 0;
 return (((m&255u)-1u)<<23)+(v>>8)+((v&255u)>128u);
}