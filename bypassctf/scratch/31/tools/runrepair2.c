#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static uint32_t crc32_tab[256];
static void crc_init(void){
    for(uint32_t i=0;i<256;i++){
        uint32_t c=i;
        for(int k=0;k<8;k++) c = (c&1)? 0xEDB88320u^(c>>1) : (c>>1);
        crc32_tab[i]=c;
    }
}
static uint32_t crc32b(const unsigned char*b,int n){
    uint32_t c=0xFFFFFFFFu;
    for(int i=0;i<n;i++) c=crc32_tab[(c^b[i])&0xff]^(c>>8);
    return c^0xFFFFFFFFu;
}

#define N 69
static unsigned char allowed[256];
static unsigned char bestPt[N];
static uint32_t target;
static int lowmode=0;
static int pref0=-1, pref1=0;
static long long tested=0, precheck_pass=0;

static int checkL(const unsigned char *L){
    /* fast prefilter: authentic multiset */
    int bar=0,d01=0;
    for(int i=0;i<N;i++){
        unsigned char c=L[i];
        if(c=='|'){ bar++; continue; }
        if(c=='0'||c=='1'){ d01++; continue; }
        if(!allowed[c]) return 0;
    }
    if(bar!=1 || d01<1 || d01>2) return 0;
    precheck_pass++;
    unsigned char cnt[256]; memset(cnt,0,256);
    for(int i=0;i<N;i++) cnt[L[i]]++;
    unsigned char C[256]; unsigned cc=0;
    for(int v=0;v<256;v++){ C[v]=cc; cc+=cnt[v]; }
    unsigned char occ[256]; memset(occ,0,256);
    unsigned char lf[N];
    for(int i=0;i<N;i++){ unsigned char c=L[i]; lf[i]=C[c]+occ[c]; occ[c]++; }
    unsigned char seen[N]; memset(seen,0,N);
    int ncy=0;
    for(int i=0;i<N;i++){
        if(!seen[i]){ ncy++; int j=i; while(!seen[j]){ seen[j]=1; j=lf[j]; } }
    }
    if(ncy!=1) return 0;
    unsigned char out[N];
    for(int p=0;p<N;p++){
        int row=p;
        for(int i=N-1;i>=0;i--){ out[i]=L[row]; row=lf[row]; }
        if(out[2]!='|') continue;
        if(out[0]<'0'||out[0]>'9') continue;
        if(out[1]<'0'||out[1]>'9') continue;
        if(pref0>=0 && (out[0]!=pref0 || out[1]!=pref1)) continue;
        int ok=1;
        for(int i=0;i<N;i++) if(!allowed[out[i]]){ ok=0; break; }
        if(!ok) continue;
        uint32_t cc=crc32b(out,N);
        if(lowmode ? ((cc&0xff)==(target&0xff)) : (cc==target)){ memcpy(bestPt,out,N); return 1; }
    }
    return 0;
}

static void emit(unsigned char *T, unsigned char *out, int *outlen, int cnt, int idx){
    unsigned char sym=T[idx];
    for(int i=0;i<cnt;i++) out[(*outlen)++]=sym;
    memmove(T+1,T,idx);
    T[0]=sym;
}

int main(int argc,char**argv){
    if(argc<3){ fprintf(stderr,"usage: %s rawhex targetcrc [mode: 0=whole raw hex incl header, we pass run hex after 7 bytes]\n",argv[0]); return 2; }
    crc_init();
    const char *hex=argv[1];
    int rb=(int)strlen(hex)/2;
    unsigned char *run=malloc(rb);
    for(int i=0;i<rb;i++){ unsigned v; sscanf(hex+2*i,"%2x",&v); run[i]=(unsigned char)v; }
    target=(uint32_t)strtoul(argv[2],0,10);
    if(argc>4 && strcmp(argv[4],"low")==0) lowmode=1;
    if(argc>5 && strlen(argv[5])==2){ pref0=argv[5][0]; pref1=argv[5][1]; }
    int np=rb/2;
    if(rb%2){ fprintf(stderr,"odd run len\n"); return 2; }
    int total=0; for(int k=0;k<np;k++) total+=run[2*k];
    if(total!=N){ fprintf(stderr,"sum counts %d != %d\n",total,N); return 2; }
    const char *al="23456789ABCDEFGHJKLMNPQRSTUVWXYZ|0123456789";
    memset(allowed,0,sizeof(allowed));
    for(const char*p=al;*p;p++) allowed[(unsigned char)*p]=1;

    /* init table from argv[3] hex (95 bytes) */
    if(argc<4){ fprintf(stderr,"need init hex argv[3]\n"); return 2; }
    if(strlen(argv[3])!=190){ fprintf(stderr,"init hex len %zu\n",strlen(argv[3])); return 2; }
    unsigned char init[95];
    for(int i=0;i<95;i++){ unsigned v; sscanf(argv[3]+2*i,"%2x",&v); init[i]=(unsigned char)v; }
    /* precompute states T0[k] and prefix outputs for original stream */
    unsigned char T0[68][95]; int L0len[68]; unsigned char L0[68][N];
    {
        unsigned char T[95]; memcpy(T,init,95); unsigned char out[N]; int ol=0;
        memcpy(T0[0],T,95); L0len[0]=0;
        for(int k=0;k<np;k++){
            emit(T,out,&ol,run[2*k],run[2*k+1]);
            if(k+1<=67){ memcpy(T0[k+1],T,95); memcpy(L0[k+1],out,ol); L0len[k+1]=ol; }
        }
    }
    /* two index substitutions: k1 < k2 */
    for(int k1=0;k1<np;k1++){
        for(int v1=0;v1<95;v1++){
            if(v1==run[2*k1+1]) continue;
            unsigned char T[95]; memcpy(T,T0[k1],95);
            unsigned char out[N]; int ol=L0len[k1]; memcpy(out,L0[k1],ol);
            emit(T,out,&ol,run[2*k1],v1);
            for(int k2=k1+1;k2<np;k2++){
                for(int v2=0;v2<95;v2++){
                    if(v2==run[2*k2+1]) continue;
                    unsigned char T2[95]; memcpy(T2,T,95);
                    unsigned char out2[N]; int ol2=ol; memcpy(out2,out,ol2);
                    emit(T2,out2,&ol2,run[2*k2],v2);
                    for(int k=k2+1;k<np;k++) emit(T2,out2,&ol2,run[2*k],run[2*k+1]);
                    tested++;
                    if(ol2==N && checkL(out2)){
                        printf("FOUND k1=%d v1=%d k2=%d v2=%d\n",k1,v1,k2,v2);
                        printf("PT="); for(int i=0;i<N;i++) putchar(bestPt[i]); printf("\n");
                        return 0;
                    }
                }
                /* advance walking state with original idx at k2 */
                emit(T,out,&ol,run[2*k2],run[2*k2+1]);
            }
        }
        fprintf(stderr,"k1=%d done tested=%lld precheck_pass=%lld\n",k1,tested,precheck_pass);
    }
    printf("NONE tested=%lld precheck_pass=%lld\n",tested,precheck_pass);
    return 1;
}
