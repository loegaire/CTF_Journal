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
static int pref0=-1, pref1=-1, expd01;
static uint32_t target; static int exactmode;
static unsigned char bestPt[N];
static int bestEdits[16][3], bestNEdits;
static long long nodes=0;
static int found=0;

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
        if(out[2]!='|') continue;
        if(pref0>=0 && (out[0]!=pref0 || out[1]!=pref1)) continue;
        if(out[0]<'0'||out[0]>'9'||out[1]<'0'||out[1]>'9') continue;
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
        if(bar!=1) return 0;
        if(pref0>=0 ? (d01!=expd01) : (d01<1 || d01>2)) return 0;
        if(checkEnd(out)){
            for(int i=0;i<ned;i++){ bestEdits[i][0]=edits[i][0]; bestEdits[i][1]=edits[i][1]; bestEdits[i][2]=edits[i][2]; }
            bestNEdits=ned;
            return 1;
        }
        return 0;
    }
    int c=cntb[k];
    int orig=idxb[k];
    int maxc = N - outlen - (np - k - 1);
    if(maxc<1) return 0;
    /* count candidates: c2 from 1..maxc; prioritize c2=c */
    unsigned char c2list[128]; int nc2=0;
    if(c<=maxc) c2list[nc2++]=c;
    for(int c2=1;c2<=maxc;c2++){ if(c2==c) continue; if(c2>N) break; c2list[nc2++]=c2; }
    for(int ci=0; ci<nc2; ci++){
        int c2=c2list[ci];
        int ccost = (c2!=c);
        if(ccost>budget) continue;
        /* index candidates */
        for(int i=0;i<95;i++){
            int icost = (i!=orig);
            if(ccost+icost>budget) continue;
            unsigned char sym=T[i];
            if(!allowc[sym]) continue;
            if(sym=='|' && bar+c2>1) continue;
            if((sym=='0'||sym=='1') && d01+c2>expd01) continue;
            unsigned char T2[95]; memcpy(T2,T,95);
            memmove(T2+1,T2,i); T2[0]=sym;
            for(int q=0;q<c2;q++) out[outlen+q]=sym;
            int nb=budget-ccost-icost;
            int nned=ned;
            int saved[3];
            if(ccost+icost>0){
                edits[ned][0]=k; edits[ned][1]=orig; edits[ned][2]=i;
                saved[0]=k; saved[1]=orig; saved[2]=i;
                /* also record count change: store c2 in edits[ned][?] - we reuse [2] if icost==0 */
                if(ccost){ edits[ned][2]=i; /* encode count change in second array? simple: print later */ }
                nned=ned+1;
            }
            /* we need to remember c2 for reporting: stash in global via edit arrays: use edits[ned][2] = (c2<<16)|i? keep simple: store c2 in separate global */
            extern int editc2[16];
            if(ccost+icost>0) editc2[ned]=c2;
            if(dfs(k+1,T2,outlen+c2,out,bar+(sym=='|'?c2:0),d01+((sym=='0'||sym=='1')?c2:0),nb,nned,edits)) return 1;
        }
    }
    return 0;
}
int editc2[16];

int main(int argc,char**argv){
    if(argc<7){ fprintf(stderr,"usage: %s runhex inithex pref targetcrc exact|low maxbudget\n",argv[0]); return 2; }
    crc_init();
    const char *hex=argv[1]; int rb=strlen(hex)/2;
    unsigned char *run=malloc(rb);
    for(int i=0;i<rb;i++){ unsigned v; sscanf(hex+2*i,"%2x",&v); run[i]=v; }
    const char *ih=argv[2];
    for(int i=0;i<95;i++){ unsigned v; sscanf(ih+2*i,"%2x",&v); initT[i]=v; }
    if(strcmp(argv[3],"??")==0){ pref0=-1; pref1=-1; expd01=2; }
    else { pref0=argv[3][0]; pref1=argv[3][1]; expd01=(pref0=='0'||pref0=='1')+(pref1=='0'||pref1=='1'); }
    target=(uint32_t)strtoul(argv[4],0,10);
    exactmode = strcmp(argv[5],"exact")==0;
    int maxbudget=atoi(argv[6]);
    np=rb/2;
    for(int k=0;k<np;k++){ cntb[k]=run[2*k]; idxb[k]=run[2*k+1]; }
    const char *al="23456789ABCDEFGHJKLMNPQRSTUVWXYZ|0123456789";
    memset(allowc,0,sizeof(allowc));
    for(const char*p=al;*p;p++) allowc[(unsigned char)*p]=1;
    unsigned char T[95]; memcpy(T,initT,95);
    unsigned char out[N];
    int edits[16][3];
    if(dfs(0,T,0,out,0,0,maxbudget,0,edits)){
        printf("FOUND nedits=%d\n",bestNEdits);
        for(int i=0;i<bestNEdits;i++) printf("edit pair=%d orig_idx=%d new_idx=%d new_count=%d\n",bestEdits[i][0],bestEdits[i][1],bestEdits[i][2],editc2[i]);
        printf("PT="); for(int i=0;i<N;i++) putchar(bestPt[i]); printf("\n");
        return 0;
    }
    printf("NONE nodes=%lld\n",nodes);
    return 1;
}
