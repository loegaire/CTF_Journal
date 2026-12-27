
#include <stdio.h>
#include <stdlib.h>
#define N 24
static int cost[N][3]={{6,17,11},{19,14,5},{12,15,7},{16,14,3},{6,5,17},{14,18,18},{5,10,16},{9,3,16},{9,17,3},{4,17,14},{14,16,14},{18,11,4},{18,14,15},{15,13,9},{6,14,13},{8,11,11},{3,6,18},{5,7,13},{19,7,15},{12,19,8},{8,3,10},{18,14,6},{5,3,17},{17,14,5}};
static int val[N]={72,112,128,190,120,96,19,180,161,82,180,29,162,38,158,195,20,12,160,39,110,91,186,149};
static int B1=94,B2=89,B3=105;
static inline int idx(int a,int b,int c){ return (a*(B2+1)+b)*(B3+1)+c; }

static long long optcount=0; static unsigned int bestmask=0; static int have=0;
static int cmp_lex(unsigned int A, unsigned int B){
    int ia=0, ib=0;
    while(1){
        while(ia<N && !((A>>ia)&1)) ia++;
        while(ib<N && !((B>>ib)&1)) ib++;
        if(ia>=N && ib>=N) return 0;
        if(ia>=N) return -1;
        if(ib>=N) return 1;
        if(ia!=ib) return ia<ib ? -1 : 1;
        ia++; ib++;
    }
}
static int *G; static int SZ;
static void enumopt(int i,int a,int b,int c,int R,unsigned int mask){
    if(R==0){ optcount++; if(!have||cmp_lex(mask,bestmask)<0){bestmask=mask;have=1;} return; }
    if(i>=N) return;
    // exclude
    if(G[(size_t)(i+1)*SZ+idx(a,b,c)]==R) enumopt(i+1,a,b,c,R,mask);
    if(a>=cost[i][0]&&b>=cost[i][1]&&c>=cost[i][2]
       && val[i]+G[(size_t)(i+1)*SZ+idx(a-cost[i][0],b-cost[i][1],c-cost[i][2])]==R)
        enumopt(i+1,a-cost[i][0],b-cost[i][1],c-cost[i][2],R-val[i],mask|(1u<<i));
}
int main(){
    int size=(B1+1)*(B2+1)*(B3+1); SZ=size;
    G=calloc((size_t)(N+1)*size,sizeof(int));
    for(int i=N-1;i>=0;i--){
        int *cur=G+(size_t)i*size, *nxt=G+(size_t)(i+1)*size;
        for(int a=0;a<=B1;a++)for(int b=0;b<=B2;b++)for(int cc=0;cc<=B3;cc++){
            int best=nxt[idx(a,b,cc)];
            if(a>=cost[i][0]&&b>=cost[i][1]&&cc>=cost[i][2]){
                int cand=val[i]+nxt[idx(a-cost[i][0],b-cost[i][1],cc-cost[i][2])];
                if(cand>best) best=cand;
            }
            cur[idx(a,b,cc)]=best;
        }
    }
    int T=G[idx(B1,B2,B3)];
    enumopt(0,B1,B2,B3,T,0);
    printf("T %d optcount %lld\nbestmask %u\nitems:",T,optcount,bestmask);
    for(int i=0;i<N;i++) if((bestmask>>i)&1) printf("%d,",i);
    printf("\n");
    return 0;
}
