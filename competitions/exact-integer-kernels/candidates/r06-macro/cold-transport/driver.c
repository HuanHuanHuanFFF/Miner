uint32_t run(uint32_t verify, int32_t *stats, uint32_t *bins) {
    for (uint32_t j=0;j<512;j++) {
        const struct cell *r=bank+j;
        int32_t *out=stats+16*j;
        for(int i=0;i<3;++i) {out[4*i]=-100000000;out[4*i+1]=100000000;}
        if(!r->d){ bins[5*(j>>1)+4]+=65536;continue; }
        for(uint32_t k=0;k<65536;k++) {
            uint32_t z=j*65536+k,w=z+0xbf000000u;
            uint32_t *bin=bins+5*(j>>1);
            int32_t x=(int32_t)(z<<10),l=(int32_t)(r->b-z*(r->b&255u));
            int32_t a=(int32_t)(r->a+(uint32_t)high(x,l,0));
            uint32_t p=r->d+(uint32_t)high(x,a,0);
            if(p&30u){bin[0]++;continue;}
            if(!p)return w;
            uint32_t y=eik_exp(w),diff=0x39800000u+(p>>5)-y;
            if(diff>1)return w;
            int32_t t=(int32_t)k-32768;
            const struct patch *q=cor+j;
            int64_t v=q->d;
            int32_t coef[3]={q->c,q->b,q->a};
            for(int i=0;i<4;++i){
                int64_t product=v*t;
                if(product>=2147483648LL || product< -2147483648LL)return w;
                v=(product>>15)+(i==3?0:coef[i]);
            }
            int32_t outer=(int32_t)((uint32_t)((int64_t)x*a)>>18)+((int32_t)(p&1)-1)*16384;
            int32_t inner=(int32_t)((uint32_t)((int64_t)x*l)^0x80000000u);
            int32_t d=outer+(int32_t)(((int64_t)x*inner)>>50);
            int32_t feature[3]={outer,d,d+(int32_t)v};
            for(int i=0;i<3;i++){
                int index=4*i+(diff?0:1);
                if((diff && out[index]<feature[i]) || (!diff && out[index]>feature[i])){
                    out[index]=feature[i];out[index+2]=(int32_t)w;
                }
            }
            if(verify){
                uint32_t actual=finish(w);
                if(actual!=1 && actual!=y)return w;
                bin[actual==1?3:1+diff]++;
                if(actual==1)out[12]++;
            }
        }
    }
    return 0;
}
