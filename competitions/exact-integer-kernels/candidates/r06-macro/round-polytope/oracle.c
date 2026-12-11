/* Developer-only C harness. Doubles SELECT strict witnesses, never verify
 * them or fit a positive tile. The separately pinned exact-c supplies all
 * ranks used in exact arithmetic.
 */
#include <stdint.h>
#include <math.h>

static uint32_t rp_out(uint32_t lane, uint32_t w)
{
    if (lane == 0u) return eik_sigmoid(w);
    if (lane == 1u) return eik_sigmoid(w|0x80000000u);
    if (lane == 2u) return eik_tanh(w);
    return eik_exp(lane==4u?w|0x80000000u:w);
}

void rp_dense(uint32_t lane,uint32_t base,uint32_t n,uint32_t *ranks)
{
    for(uint32_t j=0;j<n;++j) ranks[j]=rp_out(lane,base+j);
}

void rp_subset(uint32_t lane,uint32_t base,uint32_t n,
               const uint32_t *offsets,uint32_t *ranks)
{
    for(uint32_t j=0;j<n;++j) ranks[j]=rp_out(lane,base+offsets[j]);
}

void rp_phases(uint32_t lane,int e,uint32_t step,double *dist,uint32_t *at)
{
    const uint32_t n=1u<<23;
    const double factor=ldexp(1.0,e-23);
    for (uint32_t a=0;a<n;a+=step) {
        double l=1.0,h=1.0;
        uint32_t li=a,hi=a;
        for (uint32_t j=a;j<a+step;++j) {
            double x=(double)((1u<<23)+j)*factor, y;
            if(lane==0u) y=1.0/(1.0+exp(-x));
            else if(lane==1u) y=1.0/(1.0+exp(x));
            else if(lane==2u) y=tanh(x);
            else y=exp(lane==4u?-x:x);
            int out_e;
            double q=frexp(y,&out_e)*16777216.0;
            double f=q-(double)(uint32_t)q;
            if(f<0.5) {
                if(0.5-f<l) { l=0.5-f; li=j; }
            } else {
                if(f-0.5<h) { h=f-0.5; hi=j; }
            }
        }
        dist[2*(a/step)]=l; dist[2*(a/step)+1]=h;
        at[2*(a/step)]=li; at[2*(a/step)+1]=hi;
    }
}
