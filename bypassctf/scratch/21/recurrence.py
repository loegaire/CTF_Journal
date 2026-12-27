import json, random, itertools
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq6_recurrence.json'))
p=d['modulus']; order=d['order']; traces=d['traces']; seed=d['terminal_seed']; nfc=d['forecast_count']
print("p",p,"order",order,"traces",len(traces),"seedlen",len(seed),"forecast",nfc)
# equations: for trace s (length 18), for k in 0..6: sum_j c[j]*s[10+k-j] = s[11+k] mod p (j=0 newest-first)
def row_for(s,k):
    # inputs: s[10+k], s[9+k], ..., s[k]; RHS s[11+k]
    return [s[10+k-j] for j in range(order)], s[11+k]

def solve_mod(A,b,p):
    n=len(A); m=len(A[0])
    M=[row[:]+[bv%p] for row,bv in zip(A,b)]
    r=0; piv=[]
    for col in range(m):
        sel=None
        for i in range(r,n):
            if M[i][col]%p: sel=i; break
        if sel is None: continue
        M[r],M[sel]=M[sel],M[r]
        inv=pow(M[r][col]%p,-1,p)
        M[r]=[(v*inv)%p for v in M[r]]
        for i in range(n):
            if i!=r and M[i][col]%p:
                f=M[i][col]%p
                M[i]=[(M[i][j]-f*M[r][j])%p for j in range(m+1)]
        piv.append(col); r+=1
        if r==n: break
    for i in range(r,n):
        if M[i][m]%p: return None
    x=[0]*m
    for i,col in enumerate(piv): x[col]=M[i][m]%p
    return x

# k=0 equations across all traces
eqs0=[(row_for(s,0),i) for i,s in enumerate(traces)]
print("num k=0 eqs",len(eqs0))
random.seed(1)
best=None
for trial in range(500):
    idx=random.sample(range(len(eqs0)), order)
    A=[eqs0[t][0][0] for t in idx]; b=[eqs0[t][0][1] for t in idx]
    sol=solve_mod(A,b,p)
    if sol is None: continue
    matches=sum(1 for (Arow,bv),_ in eqs0 if sum(c*x for c,x in zip(sol,Arow))%p==bv%p)
    if best is None or matches>best[0]:
        best=(matches,sol)
        print("trial",trial,"matches",matches)
print("best matches",best[0],"of",len(eqs0))
coef=best[1]
print("coef newest-first:",coef)
# check all equations per trace: valid equations are prefix k=0..a-1
valid_total=0; bad_idx=[]
for ti,s in enumerate(traces):
    okflags=[]
    for k in range(7):
        Arow,bv=row_for(s,k)
        ok=sum(c*x for c,x in zip(coef,Arow))%p==bv%p
        okflags.append(ok)
    # find first failure
    fa=next((k for k,o in enumerate(okflags) if not o),7)
    bad_idx.append(fa)
    valid_total+=fa
print("valid equations total",valid_total,"expected approx",len(traces)*3)
import collections
print("first-failure histogram",collections.Counter(bad_idx))
# forecast from terminal_seed
seq=seed[:]
for _ in range(nfc):
    nxt=sum(coef[j]*seq[-1-j] for j in range(order))%p
    seq.append(nxt)
forecast=seq[len(seed):]
print("forecast",forecast[:10],"...",forecast[-3:])
ans=','.join(map(str,coef))+'|'+','.join(map(str,forecast))
print("ANSWER:",ans[:300])
open('/home/thinh/ctf/bypassctf/scratch/21/seq6_recurrence_answer.txt','w').write(ans)
