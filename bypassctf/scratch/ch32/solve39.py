import json
rec=json.load(open('scratch/ch32/page39.json'))
o=rec['observations']; p=o['p']; vals=[v%p for v in o['values']]; t=o['t']%p; w=[v%p for v in o['weights']]
def interp(pts,p):
    n=len(pts); M=[[pow(x,k,p) for k in range(n)]+[y%p] for x,y in pts]
    for c in range(n):
        pv=next((i for i in range(c,n) if M[i][c]%p),None)
        if pv is None: return None
        M[c],M[pv]=M[pv],M[c]
        inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
        for i in range(n):
            if i!=c and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(n+1)]
    return [M[i][n] for i in range(n)]
c=interp([(i,vals[i]) for i in range(8)],p)
print('coeffs',c)
# eval and derivative
val=sum(a*pow(t,k,p) for k,a in enumerate(c))%p
der=sum(k*c[k]*pow(t,k-1,p) for k in range(1,8))%p
wsum=sum(w[k]*c[k] for k in range(8))%p
wsum_rev=sum(w[k]*c[7-k] for k in range(8))%p
print('val',val,'der',der,'wsum',wsum,'wsum_rev',wsum_rev)
out=[val,der,wsum]
open('scratch/ch32/result39.txt','w').write(json.dumps(out,separators=(',',':')))
