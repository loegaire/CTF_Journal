import json
rec=json.load(open('scratch/ch32/page15.json'))
o=rec['observations']; p=o['p']; A=[x%p for x in o['A']]; B=[x%p for x in o['B']]
def trim(a):
    a=a[:]
    while len(a)>1 and a[-1]%p==0: a.pop()
    return a
def polydivmod(a,b):
    a=trim(a); b=trim(b)
    if len(b)==1 and b[0]==0: raise ZeroDivisionError
    if len(a)<len(b): return [0],a
    q=[0]*(len(a)-len(b)+1); invb=pow(b[-1],-1,p)
    while len(a)>=len(b) and not (len(a)==1 and a[0]==0):
        d=len(a)-len(b); f=a[-1]*invb%p; q[d]=f
        for i in range(len(b)): a[i+d]=(a[i+d]-f*b[i])%p
        a=trim(a)
    return trim(q),trim(a)
def polyadd(a,b):
    n=max(len(a),len(b)); r=[0]*n
    for i in range(n):
        r[i]=((a[i] if i<len(a) else 0)+(b[i] if i<len(b) else 0))%p
    return trim(r)
def polysub(a,b):
    n=max(len(a),len(b)); r=[0]*n
    for i in range(n):
        r[i]=((a[i] if i<len(a) else 0)-(b[i] if i<len(b) else 0))%p
    return trim(r)
def polymul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): r[i+j]=(r[i+j]+x*y)%p
    return trim(r)
def polyinv_mod(a,mod):
    # extended euclid
    r0,r1=trim(mod),trim(a)
    s0,s1=[0],[1]
    while not (len(r1)==1 and r1[0]==0):
        q,r2=polydivmod(r0,r1)
        r0,r1=r1,r2
        s0,s1=s1,polysub(s0,polymul(q,s1))
    # r0 is gcd constant
    assert len(r0)==1 and r0[0]!=0, r0
    inv=pow(r0[0],-1,p)
    return trim([(c*inv)%p for c in s0])
mod=[0]*18
mod[0]=(-1)%p; mod[1]=(-1)%p; mod[17]=1
# verify mod: t^17 - t - 1
Ainv=polyinv_mod(A,mod)
X=polydivmod(polymul(Ainv,B),mod)[1]
X=X+[0]*(17-len(X))
print('X',X[:17])
# verify A*X mod mod == B
prod=polydivmod(polymul(A,X),mod)[1]
print('verify',prod==trim(B), prod)
open('scratch/ch32/result15.txt','w').write(json.dumps(X[:17],separators=(',',':')))
