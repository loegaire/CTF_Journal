import json
rec=json.load(open('scratch/ch32/page27.json'))
o=rec['observations']; p=o['p']; F=[x%p for x in o['F']]; Q=[x%p for x in o['Q']]; R=[x%p for x in o['R']]
def trim(a):
    a=a[:]
    while len(a)>1 and a[-1]%p==0: a.pop()
    return a
def divmodp(a,b):
    a=trim(a); b=trim(b); invb=pow(b[-1],-1,p)
    if len(a)<len(b): return [0],a
    q=[0]*(len(a)-len(b)+1)
    while len(a)>=len(b) and not (len(a)==1 and a[0]==0):
        d=len(a)-len(b); f=a[-1]*invb%p; q[d]=f
        for i in range(len(b)): a[i+d]=(a[i+d]-f*b[i])%p
        a=trim(a)
    return trim(q),a
def sub(a,b):
    n=max(len(a),len(b)); r=[0]*n
    for i in range(n): r[i]=((a[i] if i<len(a) else 0)-(b[i] if i<len(b) else 0))%p
    return trim(r)
def gcd(a,b):
    a=trim(a); b=trim(b)
    while not (len(b)==1 and b[0]==0):
        _,r=divmodp(a,b); a,b=b,r
    inv=pow(a[-1],-1,p)
    return [(c*inv)%p for c in a]
QR=sub(Q,R)
print('QR',QR)
H=gcd(F,QR)
print('gcd deg',len(H)-1,'H',H)
# check F factor roots if H deg > 4
if len(H)-1==4:
    open('scratch/ch32/result27.txt','w').write(json.dumps(H,separators=(',',':')))
else:
    # factor H into linear factors to see choices; also check divisors of F degree4 that divide QR
    roots=[x for x in range(p) if sum(c*pow(x,k,p) for k,c in enumerate(F))%p==0]
    print('F roots',roots)
    # roots common with QR
    def ev(c,x): return sum(a*pow(x,k,p) for k,a in enumerate(c))%p
    common=[r for r in roots if ev(QR,r)==0]
    print('common roots',common,'count',len(common))
