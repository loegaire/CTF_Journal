import json
rec=json.load(open('scratch/ch32/page38.json'))
o=rec['observations']; p=o['p']; P=[v%p for v in o['P']]; Q=[v%p for v in o['Q']]
def ev(c,x): return sum(a*pow(x,k,p) for k,a in enumerate(c))%p
s=Q[1]*pow(P[1],-1,p)%p
print('s',s)
ok=all(P[k]*pow(s,k,p)%p==Q[k] for k in range(len(P)))
print('all coeff match',ok)
if not ok:
    for ss in range(p):
        if all(P[k]*pow(ss,k,p)%p==Q[k] for k in range(len(P))): s=ss; print('brute s',s); break
out=[s,[ev(P,s*i%p) for i in range(1,8)]]
print('out',out)
open('scratch/ch32/result38.txt','w').write(json.dumps(out,separators=(',',':')))
