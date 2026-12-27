
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int best=2000000000; static int bestassign[11]; static long long bestcount=0; static long long nodes=0;
static int P[11][11]={
{734,59,-1,228,-1,463,287,-1,-1,274,-1},
{-1,-1,595,62,-1,586,152,93,642,474,582},
{-1,-1,-1,247,749,673,55,-1,185,260,376},
{225,578,235,178,486,520,150,-1,647,-1,785},
{-1,-1,90,65,747,652,781,-1,752,271,204},
{-1,205,258,-1,713,251,-1,632,703,-1,136},
{272,559,726,409,475,-1,466,91,635,171,419},
{217,187,709,790,-1,329,92,-1,255,735,-1},
{787,485,130,-1,-1,542,738,-1,-1,-1,-1},
{-1,746,546,62,460,-1,-1,-1,264,64,-1},
{-1,733,397,-1,585,629,161,-1,162,147,252}
};
static int D[11][11]={
{0,46,24,23,41,32,59,20,35,26,25},
{46,0,34,41,25,36,19,26,41,20,45},
{24,34,0,47,45,56,47,32,59,16,49},
{23,41,47,0,36,9,54,15,12,31,4},
{41,25,45,36,0,29,18,21,36,29,40},
{32,36,56,9,29,0,47,24,7,40,11},
{59,19,47,54,18,47,0,39,54,33,58},
{20,26,32,15,21,24,39,0,27,16,19},
{35,41,59,12,36,7,54,27,0,43,10},
{26,20,16,31,29,40,33,16,43,0,33},
{25,45,49,4,40,11,58,19,10,33,0}
};
static int I[11][11]={
{0,3,3,3,0,0,5,5,0,5,1},
{3,0,6,5,2,6,1,4,3,2,3},
{3,6,0,5,6,4,0,3,3,1,5},
{3,5,5,0,3,1,5,5,6,0,1},
{0,2,6,3,0,3,1,4,1,4,6},
{0,6,4,1,3,0,0,4,4,6,6},
{5,1,0,5,1,0,0,3,6,5,4},
{5,4,3,5,4,4,3,0,4,1,3},
{0,3,3,6,1,4,6,4,0,5,6},
{5,2,1,0,4,6,5,1,5,0,3},
{1,3,5,1,6,6,4,3,6,3,0}
};

static int order[11]={0,1,2,3,4,5,6,7,8,9,10};
static int asg[11]; static int used[11];
static void dfs(int depth,int cost){
    nodes++;
    if(cost>=best) return;
    if(depth==11){
        if(cost<best){best=cost; memcpy(bestassign,asg,sizeof(asg)); bestcount=1;}
        else if(cost==best){bestcount++;}
        return;
    }
    int lb=0;
    for(int d=depth; d<11; d++){
        int i=order[d]; int mn=2000000000;
        for(int s=0;s<11;s++) if(!used[s]&&P[i][s]>=0&&P[i][s]<mn) mn=P[i][s];
        if(mn==2000000000) return;
        lb+=mn;
    }
    if(cost+lb>=best) return;
    int i=order[depth];
    for(int s=0;s<11;s++){
        if(used[s]||P[i][s]<0) continue;
        int add=P[i][s];
        for(int d=0;d<depth;d++){ int j=order[d]; add+=I[i][j]*D[s][asg[j]]; }
        used[s]=1; asg[i]=s;
        dfs(depth+1,cost+add);
        used[s]=0;
    }
}
int main(){
    memset(used,0,sizeof(used));
    dfs(0,0);
    printf("best %d count %lld nodes %lld\nassign:",best,bestcount,nodes);
    for(int i=0;i<11;i++) printf("%d%c",bestassign[i],i==10?'\n':',');
    return 0;
}
