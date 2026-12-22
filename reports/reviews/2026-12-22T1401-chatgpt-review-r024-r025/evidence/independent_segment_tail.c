/* Independent segmented factorization of a_n, followed by a central-value sum.
 * Usage: independent_segment N B Qd '[a1,a2,a3,a4,a6]'
 * No array indexed by the full range is allocated. Set DUMP_COEFF for controls.
 */
#include <pari/pari.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <float.h>
#include <fenv.h>
#include <limits.h>
#define BLOCK (1u<<20)
typedef struct {uint32_t key; int32_t value;} Entry;
static Entry *cache; static size_t cap,used;
static size_t hashkey(uint32_t x) {
    uint32_t z=x;z^=z>>16;z*=0x7feb352dU;z^=z>>15;z*=0x846ca68bU;z^=z>>16;
    return (size_t)z;
}
static void grow(void) {
    size_t oldcap=cap;Entry *old=cache;
    cap=cap?2*cap:((size_t)1<<20);
    cache=calloc(cap,sizeof(*cache));if(!cache){fprintf(stderr,"cache allocation failed\n");exit(12);}
    used=0;
    for(size_t i=0;i<oldcap;i++)if(old[i].key){
        size_t j=hashkey(old[i].key)&(cap-1);
        while(cache[j].key)j=(j+1)&(cap-1);
        cache[j]=old[i];used++;
    }
    free(old);
}
static long cached_ap(GEN E,uint32_t p) {
    if(!cap || used*10>=cap*7)grow();
    size_t j=hashkey(p)&(cap-1);
    while(cache[j].key && cache[j].key!=p)j=(j+1)&(cap-1);
    if(cache[j].key)return cache[j].value;
    pari_sp av=avma;
    long ap=itos(ellap(E,utoipos(p)));avma=av;
    if((long double)ap*ap>4.0L*p){fprintf(stderr,"Hasse check failed\n");exit(13);}
    cache[j].key=p;cache[j].value=(int32_t)ap;used++;return ap;
}
int main(int argc,char **argv) {
    if(argc!=5 || LDBL_MANT_DIG!=64 || fegetround()!=FE_TONEAREST) return 2;
    uint64_t N=strtoull(argv[1],0,10), Qd=strtoull(argv[3],0,10);
    uint64_t B=strtoull(argv[2],0,10);
    if(B<2 || B>1000000000ULL) return 3;
    long double q=(long double)Qd/9223372036854775808.0L;
    if(q<0.125L || q>=1) return 4;
    uint32_t root=(uint32_t)sqrtl((long double)B);
    while((uint64_t)(root+1)*(root+1)<=B)root++;
    while((uint64_t)root*root>B)root--;
    uint8_t *com=calloc(root+1,1);
    uint32_t *ps=malloc((root+1)*sizeof(*ps));
    int64_t (*powers)[64]=calloc(root+1,sizeof(*powers));
    uint32_t *rem=malloc(BLOCK*sizeof(*rem));
    int64_t *coef=malloc(BLOCK*sizeof(*coef));
    if(!com||!ps||!powers||!rem||!coef)return 5;
    pari_init(256000000,1000000);
    GEN E=ellinit(gp_read_str(argv[4]),NULL,DEFAULTPREC);
    if(!E)return 6;
    unsigned np=0;
    for(uint32_t p=2;p<=root;p++) {
        if(com[p])continue;
        if(p<=root/p)for(uint32_t j=p*p;j<=root;j+=p)com[j]=1;
        ps[np]=p;
        pari_sp av=avma;
        long ap=itos(ellap(E,utoipos(p)));avma=av;
        if((long double)ap*ap>4.0L*p)return 7;
        int64_t *v=powers[np];v[0]=1;v[1]=ap;
        uint64_t pp=p;unsigned e=1;
        while(pp<=B/p) {
            pp*=p;
            v[e+1]=(N%p==0)?v[e]*ap:ap*v[e]-(int64_t)p*v[e-1];
            if(v[e+1]>INT32_MAX||v[e+1]<-INT32_MAX)return 8;
            e++;
        }
        np++;
    }
    uint64_t start=1;
    if(getenv("START_N")) start=strtoull(getenv("START_N"),NULL,10);
    if(start<1 || start>B) return 14;
    long double power=1, S=0, A=0;
    /* Repeated multiplication preserves the same power-error bound as the full sum. */
    for(uint64_t n=1;n<start;n++) power*=q;
    int dump=getenv("DUMP_COEFF")!=NULL;
    for(uint64_t L=start;L<=B;L+=BLOCK) {
        uint64_t H=L+BLOCK-1;if(H>B)H=B;
        if((L-start)%(64ULL*BLOCK)==0){fprintf(stderr,"processed %" PRIu64 "/%" PRIu64 " cached %zu\n",L-1,B,used);fflush(stderr);}
        unsigned len=(unsigned)(H-L+1);
        for(unsigned i=0;i<len;i++){rem[i]=(uint32_t)(L+i);coef[i]=1;}
        for(unsigned j=0;j<np;j++){
            uint32_t p=ps[j];if((uint64_t)p*p>H)break;
            uint64_t start=((L+p-1)/p)*p;
            for(uint64_t n=start;n<=H;n+=p) {
                unsigned i=(unsigned)(n-L),e=0;
                while(rem[i]%p==0){rem[i]/=p;e++;}
                if(e)coef[i]*=powers[j][e];
            }
        }
        for(unsigned i=0;i<len;i++) {
            if(rem[i]>1) {
                long ap=cached_ap(E,rem[i]);
                coef[i]*=ap;
            }
            if(coef[i]>INT32_MAX||coef[i]<-INT32_MAX)return 10;
            uint64_t n=L+i;
            if(dump)printf("A %" PRIu64 " %" PRId64 "\n",n,coef[i]);
            power*=q;
            long double term=(2.0L*(long double)coef[i]/(long double)n)*power;
            S+=term;A+=fabsl(term);
        }
    }
    if(power<LDBL_MIN*0x1p64L)return 11;
    printf("S %.21Le\nABSUM %.21Le\n",S,A);
    pari_close();free(cache);free(com);free(ps);free(powers);free(rem);free(coef);return 0;
}
