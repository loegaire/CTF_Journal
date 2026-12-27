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
static unsigned char allowc[256];
static unsigned char initT[95];
static unsigned char cntb[200], idxb[200];
static int np;
static int pref0, pref1, expd01;
static uint32_t target; static int exactmode;
static unsigned char bestPt[N];
static int bestEdits[16][3], bestNEdits;
static long long nodes=0, found=0;
static int maxbudget;

static int checkEnd(const unsigned char *L){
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
        if(out[0]!=pref0 || out[1]!=pref1 || out[2]!='|') continue;
        int ok=1;
        for(int i=0;i<N;i++) if(!allowc[out[i]]){ ok=0; break; }
        if(!ok) continue;
        uint32_t cc2=crc32b(out,N);
        if(exactmode ? (cc2==target) : ((cc2&0xff)==(target&0xff))){
            memcpy(bestPt,out,N);
            return 1;
        }
    }
    return 0;
}

static int dfs(int k, unsigned char *T, int outlen, unsigned char *out, int bar, int d01, int budget, int ned, int edits[][3]){
    nodes++;
    if(found) return 1;
    if(bar>1 || d01>expd01) return 0;
    if(k==np){
        if(outlen!=N) return 0;
        if(bar!=1 || d01!=expd01) return 0;
        if(checkEnd(out)){
            for(int i=0;i<ned;i++){ bestEdits[i][0]=edits[i][0]; bestEdits[i][1]=edits[i][1]; bestEdits[i][2]=edits[i][2]; }
            bestNEdits=ned;
            return 1;
        }
        return 0;
    }
    int c=cntb[k];
    if(outlen+c>N) return 0;
    int orig=idxb[k];
    /* no edit */
    {
        unsigned char sym=T[orig];
        if(allowc[sym] && !(sym=='|' && bar+c>1) && !((sym=='0'||sym=='1') && d01+c>expd01)){
            unsigned char T2[95]; memcpy(T2,T,95);
            memmove(T2+1,T2,orig); T2[0]=sym;
            for(int i=0;i<c;i++) out[outlen+i]=sym;
            if(dfs(k+1,T2,outlen+c,out,bar+(sym=='|'?c:0),d01+((sym=='0'||sym=='1')?c:0),budget,ned,edits)) return 1;
        }
    }
    if(budget>0){
        for(int i=0;i<95;i++){
            if(i==orig) continue;
            unsigned char sym=T[i];
            if(!allowc[sym]) continue;
            if(sym=='|' && bar+c>1) continue;
            if((sym=='0'||sym=='1') && d01+c>expd01) continue;
            unsigned char T2[95]; memcpy(T2,T,95);
            memmove(T2+1,T2,i); T2[0]=sym;
            for(int q=0;q<c;q++) out[outlen+q]=sym;
            edits[ned][0]=k; edits[ned][1]=orig; edits[ned][2]=i;
            if(dfs(k+1,T2,outlen+c,out,bar+(sym=='|'?c:0),d01+((sym=='0'||sym=='1')?c:0),budget-1,ned+1,edits)) return 1;
        }
    }
    return 0;
}

int main(int argc,char**argv){
    if(argc<7){ fprintf(stderr,"usage: %s runhex inithex pref(2) targetcrc exact|low maxbudget\n",argv[0]); return 2; }
    crc_init();
    const char *hex=argv[1]; int rb=strlen(hex)/2;
    unsigned char *run=malloc(rb);
    for(int i=0;i<rb;i++){ unsigned v; sscanf(hex+2*i,"%2x",&v); run[i]=v; }
    const char *ih=argv[2];
    for(int i=0;i<95;i++){ unsigned v; sscanf(ih+2*i,"%2x",&v); initT[i]=v; }
    pref0=argv[3][0]; pref1=argv[3][1];
    expd01=(pref0=='0'||pref0=='1')+(pref1=='0'||pref1=='1');
    target=(uint32_t)strtoul(argv[4],0,10);
    exactmode = strcmp(argv[5],"exact")==0;
    maxbudget=atoi(argv[6]);
    np=rb/2;
    int tot=0;
    for(int k=0;k<np;k++){ cntb[k]=run[2*k]; idxb[k]=run[2*k+1]; tot+=cntb[k]; }
    if(tot!=N){ fprintf(stderr,"sum counts %d != 69\n",tot); return 2; }
    const char *al="23456789ABCDEFGHJKLMNPQRSTUVWXYZ|0123456789";
    memset(allowc,0,sizeof(allowc));
    for(const char*p=al;*p;p++) allowc[(unsigned char)*p]=1;
    unsigned char T[95]; memcpy(T,initT,95);
    unsigned char out[N];
    int edits[16][3];
    if(dfs(0,T,0,out,0,0,maxbudget,0,edits)){
        printf("FOUND nedits=%d\n",bestNEdits);
        for(int i=0;i<bestNEdits;i++) printf("edit pair=%d orig=%d new=%d\n",bestEdits[i][0],bestEdits[i][1],bestEdits[i][2]);
        printf("PT="); for(int i=0;i<N;i++) putchar(bestPt[i]); printf("\n");
        return 0;
    }
    printf("NONE nodes=%lld\n",nodes);
    return 1;
}
