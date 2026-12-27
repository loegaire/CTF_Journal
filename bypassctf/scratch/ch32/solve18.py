import json
rec=json.load(open('scratch/ch32/page18.json'))
o=rec['observations']; p=o['p']; F=[x%p for x in o['F']]; n=o['truncation']
def mul(a,b,n):
    r=[0]*n
    for i,x in enumerate(a):
        if x==0: continue
        for j,y in enumerate(b):
            if i+j>=n: break
            r[i+j]=(r[i+j]+x*y)%p
    return r
def compose(F,G,n):
    # F constant-first, F[0]=0
    # Horner or powers
    res=[0]*n
    # accumulate sum F[k] G^k
    power=[0]*n; power[0]=1
    for k in range(len(F)):
        if F[k]:
            for i in range(n): res[i]=(res[i]+F[k]*power[i])%p
        power=mul(power,G,n)
    return res
G=[0]*n
invf1=pow(F[1],-1,p)
for k in range(1,n):
    comp=compose(F,G,n)
    target=1 if k==1 else 0
    gk=(target-comp[k])*invf1%p
    G[k]=gk
comp=compose(F,G,n)
print('G',G)
print('comp',comp)
print('verify',comp[0]==0 and comp[1]==1 and all(c==0 for c in comp[2:]))
open('scratch/ch32/result18.txt','w').write(json.dumps(G,separators=(',',':')))
