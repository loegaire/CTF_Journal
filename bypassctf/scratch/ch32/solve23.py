import json
rec=json.load(open('scratch/ch32/page23.json'))
o=rec['observations']; p=o['p']; F=[x%p for x in o['polynomial']]
def trim(a):
    a=a[:]
    while len(a)>1 and a[-1]%p==0: a.pop()
    return a
def divmodp(a,b):
    a=trim(a); invb=pow(b[-1],-1,p); q=[0]*max(1,len(a)-len(b)+1)
    while len(a)>=len(b) and not (len(a)==1 and a[0]==0):
        d=len(a)-len(b); f=a[-1]*invb%p; q[d]=f
        for i in range(len(b)): a[i+d]=(a[i+d]-f*b[i])%p
        a=trim(a)
    return trim(q),a
def is_irred_quad(a,b):
    # x^2 + a x + b irreducible iff discriminant a^2-4b is non-square mod p
    disc=(a*a-4*b)%p
    return disc!=0 and pow(disc,(p-1)//2,p)==p-1
factors=[]
cur=trim(F)
for a in range(p):
    for b in range(p):
        if not is_irred_quad(a,b): continue
        q=[b,a,1]
        qq,r=divmodp(cur,q)
        if r==[0]:
            factors.append(q); cur=qq
print('factors',factors,'remaining',cur)
# ensure degree 0 remaining
assert cur==[1]
factors.sort()
out=factors
print('out',out)
open('scratch/ch32/result23.txt','w').write(json.dumps(out,separators=(',',':')))
