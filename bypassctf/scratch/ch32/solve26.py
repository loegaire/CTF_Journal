import json
rec=json.load(open('scratch/ch32/page26.json'))
o=rec['observations']; p=o['p']; P=o['P']; Q=o['Q']
def ev(c,x,p):
    v=0
    for a in reversed(c): v=(v*x+a)%p
    return v
def translate(P,s,p):
    # compute P(t+s) via binomial
    n=len(P)-1; Qq=[0]*(n+1)
    from math import comb
    for k in range(n+1):
        for j in range(k+1):
            Qq[j]=(Qq[j]+P[k]*comb(k,j)*pow(s,k-j,p))%p
    return Qq
s=(Q[5]-P[5])*pow((6*P[6])%p,-1,p)%p
print('s',s)
print('translate matches Q',translate(P,s,p)==[q%p for q in Q])
# also brute force if needed
if translate(P,s,p)!=[q%p for q in Q]:
    for ss in range(p):
        if translate(P,ss,p)==[q%p for q in Q]: print('brute s',ss); s=ss; break
out=[s,ev(P,s,p),ev(P,2*s%p,p),ev(Q,1,p)]
print('out',out)
open('scratch/ch32/result26.txt','w').write(json.dumps(out,separators=(',',':')))
