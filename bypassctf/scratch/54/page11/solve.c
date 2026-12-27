#include <stdio.h>
#include <limits.h>
int n; long long place[16][16], dist[16][16], inter[16][16];
int assign_[16]; int best_assign[16]; long long best=LLONG_MAX; long long best_count=0; long long leaves=0;
void dfs(int i, int mask, long long cost){
    if(i==n){
        leaves++;
        if(cost<best){best=cost; best_count=1; for(int k=0;k<n;k++) best_assign[k]=assign_[k];}
        else if(cost==best){best_count++;}
        return;
    }
    for(int s=0;s<n;s++){
        if(place[i][s]<0) continue;
        if(mask & (1<<s)) continue;
        long long add=place[i][s];
        for(int j=0;j<i;j++){
            long long c=inter[j][i];
            if(c) add += c*dist[assign_[j]][s];
        }
        assign_[i]=s;
        dfs(i+1, mask|(1<<s), cost+add);
    }
}
int main(){
    FILE*f=fopen("scratch/54/page11/data.txt","r");
    if(fscanf(f,"%d",&n)!=1) return 1;
    for(int i=0;i<n;i++) for(int s=0;s<n;s++) fscanf(f,"%lld",&place[i][s]);
    for(int i=0;i<n;i++) for(int s=0;s<n;s++) fscanf(f,"%lld",&dist[i][s]);
    for(int i=0;i<n;i++) for(int s=0;s<n;s++) fscanf(f,"%lld",&inter[i][s]);
    fclose(f);
    dfs(0,0,0);
    printf("leaves=%lld best=%lld best_count=%lld\n",leaves,best,best_count);
    printf("assign=");
    for(int i=0;i<n;i++) printf("%s%d", i?",":"", best_assign[i]);
    printf("\n");
    return 0;
}
