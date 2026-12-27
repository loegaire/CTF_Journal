import json
rec=json.load(open('scratch/ch32/page11.json'))
o=rec['observations']; p=o['p']; A=[x%p for x in o['A']]; B=[x%p for x in o['B']]
def trim(a):
    while len(a)>1 and a[-1]%p==0: a.pop()
    return a
def polydivmod(a,b):
    a=a[:]; b=trim(b[:])
    if len(a)<len(b): return [0],trim(a)
    q=[0]*(len(a)-len(b)+1)
    invb=pow(b[-1],-1,p)
    while len(a)>=len(b) and any(a):
        d=len(a)-len(b); f=a[-1]*invb%p; q[d]=f
        for i in range(len(b)): a[i+d]=(a[i+d]-f*b[i])%p
        trim(a)
    return trim(q),trim(a)
def gcd(a,b):
    a=trim(a[:]); b=trim(b[:])
    while not (len(b)==1 and b[0]==0):
        _,r=polydivmod(a,b); a,b=b,r
    inv=pow(a[-1],-1,p)
    return [(c*inv)%p for c in a]
g=gcd(A,B)
print('gcd',g)
open('scratch/ch32/result11.txt','w').write(json.dumps(g,separators=(',',':')))
