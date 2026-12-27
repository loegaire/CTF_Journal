import json, hashlib, math
d=json.load(open('scratch/archive/folio09.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
rows=o['rows']; want=o['answer_sha256']
print('rows',len(rows),'sha',want)
def sqrt_mod(a,p):
    a%=p
    if a==0: return 0
    if pow(a,(p-1)//2,p)!=1: return None
    # tonelli-shanks
    if p%4==3: return pow(a,(p+1)//4,p)
    q=p-1; s=0
    while q%2==0: q//=2; s+=1
    z=next(x for x in range(2,p) if pow(x,(p-1)//2,p)==p-1)
    m=s; c=pow(z,q,p); t=pow(a,q,p); r=pow(a,(q+1)//2,p)
    while t!=1:
        i=0; tt=t
        while tt!=1: tt=tt*tt%p; i+=1
        b=pow(c,1<<(m-i-1),p); m=i; c=b*b%p; t=t*c%p; r=r*b%p
    return r
mods=[]; rems=[]
for idx,(p,S,P,a,b,q,cubic) in enumerate(rows):
    disc=(S*S-4*P)%p
    r=sqrt_mod(disc,p)
    print('row',idx,'p',p,'disc',disc,'sqrt',r)
    if r is None: continue
    inv2=pow(2,-1,p)
    roots=[((S+r)*inv2)%p, ((S-r)*inv2)%p]
    roots=list(dict.fromkeys(roots))
    valid=[]
    for v in roots:
        qv=(a*v*v+b*v)%p
        cv=(v*v*v+3*v+5)%p
        print('  root',v,'qtag',qv,'==',q,'?',qv==q,'ctag',cv,'==',cubic,'?',cv==cubic)
        if qv==q and cv==cubic: valid.append(v)
    print('  valid',valid)
    if len(valid)==1:
        mods.append(p); rems.append(valid[0])
print('valid rows',len(mods))
if len(mods)==len(rows):
    # CRT
    N=0; M=1
    for r,m in zip(rems,mods):
        t=((r-N)%m)*pow(M%m,-1,m)%m
        N+=M*t; M*=m
    print('M bits',M.bit_length(),'N',N,'N bits',N.bit_length(),'limit 105 ok',N < (1<<105))
    h=hashlib.sha256(str(N).encode()).hexdigest()
    print('sha str',h,'match',h==want)
    # maybe sha of bytes or hex
    for rep in [str(N), hex(N), f'{N:x}', str(N).encode().hex()]:
        hh=hashlib.sha256(rep.encode()).hexdigest()
        if hh==want: print('MATCH encoding',rep)
    if h==want:
        open('scratch/archive/rec9_0_answer.txt','w').write(str(N))
