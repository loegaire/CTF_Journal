import json, math, hashlib
d=json.load(open('scratch/archive/folio13.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
p=o['p']; cal=o['calibration']; target=o['target']; want=o['answer_sha256']
print('p',p,'cal',cal,'target',len(target),'sha',want)
g=3; n=p-1
# BSGS
m=math.isqrt(n)+1
baby={}; e=1
for j in range(m):
    baby.setdefault(e,j); e=e*g%p
factor=pow(pow(g,m,p),-1,p)
def dlog(y):
    y%=p
    if y==0: return None
    cur=y
    for i in range(m+1):
        if cur in baby:
            x=i*m+baby[cur]
            if x<n and pow(g,x,p)==y: return x
        cur=cur*factor%p
    return None
es=[]
for base,val in cal:
    assert base%p==3
    ee=dlog(val)
    es.append(ee)
print('exponents',es,'all odd?',all(e%2==1 for e in es))
# targets dlogs
Ds=[dlog(t) for t in target]
print('target dlogs',Ds)
# Hypothesis A: D = e_c * ascii mod 65536
msgA=[]
for j,D in enumerate(Ds):
    cidx=j%8; e=es[cidx]
    s=D*pow(e,-1,65536)%65536
    msgA.append(s)
print('hypA codes',msgA)
print('hypA ascii',''.join(chr(x) if 32<=x<127 else '?' for x in msgA))
# Hypothesis B: target = ascii^{e_c} -> ascii = target^{inv(e_c)} mod p
msgB=[]
invs=[pow(e,-1,65536) for e in es]
for j,t in enumerate(target):
    cidx=j%8; s=pow(t,invs[cidx],p)
    msgB.append(s)
print('hypB codes',msgB)
print('hypB ascii',''.join(chr(x) if 32<=x<127 else '?' for x in msgB))
for name,codes in [('A',msgA),('B',msgB)]:
    if all(32<=x<127 for x in codes):
        s=''.join(chr(x) for x in codes)
        print(name,'sha',hashlib.sha256(s.encode()).hexdigest()==want,repr(s))
        if hashlib.sha256(s.encode()).hexdigest()==want:
            open('scratch/archive/rec13_1_answer.txt','w').write(s)
