import json, itertools
rec=json.load(open('scratch/ch32/page29.json'))
o=rec['observations']; p=o['p']; n=7
A=[[x%p for x in r] for r in o['A']]; B=[[x%p for x in r] for r in o['B']]
sols=[]
for perm in itertools.permutations(range(n)):
    # perm[i]=c_i
    # derive w from column 0: B[i][0] = w_i * A[c_i][c_0] / w_0, w_0=1
    c0=perm[0]
    ok=True; w=[0]*n; w[0]=1
    for i in range(1,n):
        a=A[perm[i]][c0]
        if a==0:
            if B[i][0]!=0: ok=False; break
            w[i]=None
        else:
            w[i]=B[i][0]*pow(a,-1,p)%p
    if not ok: continue
    if any(x is None for x in w): continue
    # verify all entries
    ok=True
    for i in range(n):
        for j in range(n):
            lhs=B[i][j]*w[j]%p
            rhs=w[i]*A[perm[i]][perm[j]]%p
            if lhs!=rhs: ok=False; break
        if not ok: break
    if ok:
        sols.append((list(perm),w))
        print('FOUND',perm,w)
print('total',len(sols))
if sols:
    out=[sols[0][0],sols[0][1]]
    open('scratch/ch32/result29.txt','w').write(json.dumps(out,separators=(',',':')))
