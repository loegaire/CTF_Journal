import re, json
html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_036.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
n=j['vertices']; C=j['diagonal_cost']
print("n",n,"matrix",len(C),len(C[0]),"symmetric",all(C[i][k]==C[k][i] for i in range(n) for k in range(n)))
def is_boundary(a,b):
    return b==a+1 or (a==0 and b==n-1)
def w(a,b):
    if a>b: a,b=b,a
    return 0 if is_boundary(a,b) else C[a][b]
dp=[[None]*n for _ in range(n)]
for i in range(n-1):
    dp[i][i+1]=(0,())
for length in range(3,n+1):
    for i in range(0,n-length+1):
        jj=i+length-1
        best=None
        for k in range(i+1,jj):
            lc,lt=dp[i][k]; rc,rt=dp[k][jj]
            add=[]
            if not is_boundary(i,k): add.append((i,k))
            if not is_boundary(k,jj): add.append((k,jj))
            tup=tuple(sorted(lt+rt+tuple(add)))
            cost=lc+rc+w(i,k)+w(k,jj)
            cand=(cost,tup)
            if best is None or cand<best: best=cand
        dp[i][jj]=best
cost,tup=dp[0][n-1]
print("cost",cost,"ndiags",len(tup),"expected",n-3)
print("sum weights",sum(C[a][b] for a,b in tup))
print("diags",tup)
ans=f"{cost}|"+','.join(f"{a}-{b}" for a,b in tup)
print("ANSWER len",len(ans))
print(ans)
open('fracture_answer.txt','w').write(ans)
