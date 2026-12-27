import json
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq8_alignment.json'))
A=d['first']; B=d['second']; SUB=d['substitution']; DEL=d['deletion']; INS=d['insertion']
m=len(A); n=len(B)
print("lens",m,n)
import functools
INF=10**9
# dp[i][j] min cost to align A[i:], B[j:]
dp=[[0]*(n+1) for _ in range(m+1)]
op=[[None]*(n+1) for _ in range(m+1)]
for i in range(m-1,-1,-1):
    dp[i][n]=DEL[A[i]]+dp[i+1][n]; op[i][n]='D'
for j in range(n-1,-1,-1):
    dp[m][j]=INS[B[j]]+dp[m][j+1]; op[m][j]='I'
for i in range(m-1,-1,-1):
    for j in range(n-1,-1,-1):
        cands=[(DEL[A[i]]+dp[i+1][j],'D'),(INS[B[j]]+dp[i][j+1],'I'),(SUB[A[i]][B[j]]+dp[i+1][j+1],'M')]
        mn=min(c[0] for c in cands)
        # lexicographically smallest op char among min
        best=min(c for c in cands if c[0]==mn)
        dp[i][j]=mn; op[i][j]=best[1]
print("opt cost",dp[0][0])
# reconstruct
i=j=0; ops=[]
while i<m or j<n:
    c=op[i][j]; ops.append(c)
    if c=='D': i+=1
    elif c=='I': j+=1
    else: i+=1; j+=1
s=''.join(ops)
print("op len",len(s),"counts",{c:s.count(c) for c in 'DIM'})
# verify cost
i=j=0; cost=0
for c in s:
    if c=='D': cost+=DEL[A[i]]; i+=1
    elif c=='I': cost+=INS[B[j]]; j+=1
    else: cost+=SUB[A[i]][B[j]]; i+=1; j+=1
print("verify consumed",i,j,"cost",cost)
ans=f"{cost}|{s}"
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq8_alignment_answer.txt','w').write(ans)
