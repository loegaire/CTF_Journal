
#include <stdio.h>
#include <stdlib.h>
#define N 24
static int cost[N][3]={{6,17,11},{19,14,5},{12,15,7},{16,14,3},{6,5,17},{14,18,18},{5,10,16},{9,3,16},{9,17,3},{4,17,14},{14,16,14},{18,11,4},{18,14,15},{15,13,9},{6,14,13},{8,11,11},{3,6,18},{5,7,13},{19,7,15},{12,19,8},{8,3,10},{18,14,6},{5,3,17},{17,14,5}};
static int val[N]={72,112,128,190,120,96,19,180,161,82,180,29,162,38,158,195,20,12,160,39,110,91,186,149};
static int B1=94,B2=89,B3=105;
static inline int idx(int a,int b,int c){ return (a*(B2+1)+b)*(B3+1)+c; }
int main(){
    int size=(B1+1)*(B2+1)*(B3+1);
    int *g = calloc((size_t)(N+1)*size,sizeof(int));
    for(int i=N-1;i>=0;i--){
        int *cur=g+(size_t)i*size, *nxt=g+(size_t)(i+1)*size;
        for(int a=0;a<=B1;a++)for(int b=0;b<=B2;b++)for(int c=0;c<=B3;c++){
            int best=nxt[idx(a,b,c)];
            if(a>=cost[i][0]&&b>=cost[i][1]&&c>=cost[i][2]){
                int cand=val[i]+nxt[idx(a-cost[i][0],b-cost[i][1],c-cost[i][2])];
                if(cand>best) best=cand;
            }
            cur[idx(a,b,c)]=best;
        }
    }
    int T=g[idx(B1,B2,B3)];
    printf("DP best %d\n",T);
    // greedy lex reconstruction
    int a=B1,b=B2,c=B3,R=T;
    printf("items:");
    for(int i=0;i<N;i++){
        int fits = a>=cost[i][0]&&b>=cost[i][1]&&c>=cost[i][2];
        if(R>0 && fits){
            int cand=val[i]+g[(size_t)(i+1)*size+idx(a-cost[i][0],b-cost[i][1],c-cost[i][2])];
            if(cand==R){
                printf("%d,",i); a-=cost[i][0]; b-=cost[i][1]; c-=cost[i][2]; R-=val[i];
            }
        }
    }
    printf("\nR=%d\n",R);
    return 0;
}
