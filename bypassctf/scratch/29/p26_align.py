import json
j=json.load(open('rec13_art0_0_alignment.json'))
A=j['first']; B=j['second']; S=j['substitution']; D=j['deletion']; I=j['insertion']
n=len(A); m=len(B)
print("lengths",n,m)
INF=10**18
dp=[[INF]*(m+1) for _ in range(n+1)]
dp[n][m]=0
for i in range(n,-1,-1):
    for k in range(m,-1,-1):
        if i==n and k==m: continue
        best=INF
        if i<n: best=min(best,D[A[i]]+dp[i+1][k])
        if k<m: best=min(best,I[B[k]]+dp[i][k+1])
        if i<n and k<m: best=min(best,S[A[i]][B[k]]+dp[i+1][k+1])
        dp[i][k]=best
print("opt cost",dp[0][0])
# reconstruct lexicographically smallest op string: D < I < M
i=k=0; ops=[]
while i<n or k<m:
    c=dp[i][k]
    if i<n and D[A[i]]+dp[i+1][k]==c:
        ops.append('D'); i+=1
    elif k<m and I[B[k]]+dp[i][k+1]==c:
        ops.append('I'); k+=1
    elif i<n and k<m and S[A[i]][B[k]]+dp[i+1][k+1]==c:
        ops.append('M'); i+=1; k+=1
    else: raise Exception("no trans")
opstr=''.join(ops)
print("opstr len",len(opstr),"counts",{ch:opstr.count(ch) for ch in 'DIM'})
# verify simulation cost
i=k=0; cost=0
for ch in opstr:
    if ch=='D': cost+=D[A[i]]; i+=1
    elif ch=='I': cost+=I[B[k]]; k+=1
    else: cost+=S[A[i]][B[k]]; i+=1; k+=1
assert i==n and k==m and cost==dp[0][0], (i,k,cost)
print("verified cost",cost)
ans=f"{dp[0][0]}|{opstr}"
open('p26_align_ans.txt','w').write(ans)
print("ANSWER len",len(ans), ans[:120],"...",ans[-40:])
