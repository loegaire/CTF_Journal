import sys, json, math
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
from fpylll import IntegerMatrix, LLL
d=json.load(open('syn.json')); tr=json.load(open('syn_truth.json'))
H=tr['H']; q,rows=d['captures'][0]
def rref_basis(M,q):
    M=[row[:] for row in M]; n=len(M); m=len(M[0]); r=0
    for c in range(m):
        p=None
        for i in range(r,n):
            if M[i][c]%q: p=i; break
        if p is None: continue
        M[r],M[p]=M[p],M[r]; inv=pow(M[r][c],-1,q); M[r]=[(v*inv)%q for v in M[r]]
        for i in range(n):
            if i!=r and M[i][c]%q:
                f=M[i][c]; M[i]=[(a-f*b)%q for a,b in zip(M[i],M[r])]
        r+=1
        if r==n: break
    return M[:r]
A=[[r[2][k] for k in range(38)] for r in rows]
G=[r[1] for r in rows]; B=[[r[3][k] for k in range(6)] for r in rows]
ts=[r[0] for r in rows]
Ap=[[(A[i][k]*pow(G[i],-1,q))%q for k in range(38)] for i in range(132)]
Bp=[[(B[i][k]*pow(G[i],-1,q))%q for k in range(6)] for i in range(132)]
# column vectors as rows: 38 columns of A' + 6 columns of Bp
Vrows=[[Ap[i][k] for i in range(132)] for k in range(38)] + [[Bp[i][c] for i in range(132)] for c in range(6)]
Vb=rref_basis(Vrows,q)
print("dim V'",len(Vb))
Hmat=[H[t] for t in ts]
Wrows=[[Hmat[i][l] for i in range(132)] for l in range(13)]
Wb=rref_basis(Wrows,q)
print("dim W",len(Wb))
comb=rref_basis(Vb+Wb,q)
print("dim(V+W)",len(comb),"intersection dim",len(Vb)+len(Wb)-len(comb))
# LLL on lattice {v : v mod q in U} with U = V+W
def lattice_short(basis,q,limit=8):
    n=132; rows=len(basis)
    Bmat=IntegerMatrix(rows+n, n)
    for i,row in enumerate(basis):
        for j in range(n): Bmat[i,j]=row[j]%q
    for i in range(n): Bmat[rows+i,i]=q
    LLL.reduction(Bmat)
    out=[]
    for i in range(limit):
        v=[Bmat[i,j] for j in range(n)]
        out.append((sum(x*x for x in v), v))
    return out
for name,basis in [("U=V+W",Vb+Wb),("V",Vb)]:
    sh=lattice_short(basis,q)
    print(name,"LLL short norms:",[round(math.sqrt(n),1) for n,_ in sh[:8]])
# compare with true profile cols and z cols norms
for l in range(13):
    col=[H[t][l] for t in ts]
    print("profile col",l,"norm",round(math.sqrt(sum(x*x for x in col)),1))
# does U-LLL basis span the true W? compare row spaces (mod q) of first 13 LLL rows vs Wb
shU=lattice_short(Vb+Wb,q,limit=20)
rows13=[v for _,v in shU[:13]]
print("dim span first13 LLL rows",len(rref_basis(rows13,q)))
comb2=rref_basis(rows13+Wb,q)
print("dim(span13 + W)",len(comb2),"intersect",13+13-len(comb2))
