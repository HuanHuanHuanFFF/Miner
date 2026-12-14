/* Host research: exact minimum affine-piece count in every fixed core cell. */
#define main lines_unused_main
#include "digital_lines.c"
#undef main
int main(int argc,char**argv){
    if(argc!=3)return 2;FILE*f=fopen(argv[1],"rb"),*out=fopen(argv[2],"w");if(!f||!out)return 3;
    uint32_t y[16384],word=0x3f000000;unsigned cells=0,total=0,min=UINT32_MAX,max=0;
    selftest();fprintf(out,"word,words,minimum_affine_pieces\n");
    while(fread(y,sizeof y,1,f)==1){
        unsigned pieces=1;start((Point){0,y[0]});
        for(unsigned i=1;i<16384;++i){Point p={i,y[i]};if(!push(p)){++pieces;start(p);}}
        fprintf(out,"%08"PRIx32",16384,%u\n",word,pieces);word+=16384;++cells;total+=pieces;
        if(pieces<min)min=pieces;if(pieces>max)max=pieces;
    }
    fclose(f);fclose(out);printf("{\"cells\":%u,\"total_pieces\":%u,\"minimum_pieces_per_cell\":%u,\"maximum_pieces_per_cell\":%u}\n",cells,total,min,max);
    return 0;
}
