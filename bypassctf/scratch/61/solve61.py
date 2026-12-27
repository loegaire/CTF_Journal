import wave,numpy as np,zlib,json,time
w=wave.open('artifacts/files/61_Mercys_Last_Resonance.wav','rb'); n=w.getnframes()
data=np.frombuffer(w.readframes(n),dtype='<i2').reshape(-1,2).astype(np.float64)
L=data[:3292800,0]; R=data[:3292800,1]
z=L+1j*R
blocks=z.reshape(-1,96)  # 34300 blocks
prod=blocks[:,1:]*np.conj(blocks[:,:-1])
F=np.angle(prod)/(2*np.pi)*24000.0
ns=np.arange(95); nmean=ns.mean(); nvar=((ns-nmean)**2).sum()
meanF=F.mean(axis=1)
beta=((F-meanF[:,None])*(ns-nmean)).sum(axis=1)/nvar
alpha=meanF-beta*nmean
exp_a=5500.0; exp_b=250/96
p=257
def inv(a): return pow(a%p,p-2,p)
def solve_mod(A,b,n):
    m=len(A); M=[[A[i][j]%p for j in range(n)]+[b[i]%p] for i in range(m)]
    r=0; piv=[]
    for c in range(n):
        pv=None
        for i in range(r,m):
            if M[i][c]: pv=i;break
        if pv is None: continue
        M[r],M[pv]=M[pv],M[r]
        iv=inv(M[r][c]); M[r]=[(v*iv)%p for v in M[r]]
        for i in range(m):
            if i!=r and M[i][c]:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[r][j])%p for j in range(n+1)]
        piv.append((r,c)); r+=1
    for i in range(r,m):
        if all(M[i][j]==0 for j in range(n)) and M[i][n]!=0: return None
    sol=[0]*n
    for ri,c in piv: sol[c]=M[ri][n]
    return sol
def pdivmod(a,b):
    a=a[:]
    while len(a)>1 and a[-1]%p==0: a.pop()
    while len(b)>1 and b[-1]%p==0: b.pop()
    if len(a)<len(b): return [],a
    q=[0]*(len(a)-len(b)+1)
    while len(a)>=len(b) and any(a):
        d=len(a)-len(b); coef=a[-1]*inv(b[-1])%p; q[d]=coef
        for k in range(len(b)): a[d+k]=(a[d+k]-coef*b[k])%p
        while len(a)>1 and a[-1]==0: a.pop()
    return q,a
def peval(co,x):
    v=0
    for c in reversed(co): v=(v*x+c)%p
    return v
pages={}; fails=[]; t0=time.time()
for pg in range(980):
    st=pg*35
    a0=alpha[st]; b0=beta[st]
    s=1 if abs(a0-exp_a)+abs(b0-exp_b)<abs(-a0-exp_a)+abs(-b0-exp_b) else -1
    al=alpha[st:st+35]*s; be=beta[st:st+35]*s
    syms=[]
    for i in range(35):
        a_est=(al[i]-700)/320; b_est=be[i]*96/250
        a=int(round(a_est)); b=int(round(b_est))
        if not (0<=a<=15 and 0<=b<=16): fails.append((pg,i,'range',a_est,b_est)); a=max(0,min(15,a)); b=max(0,min(16,b))
        syms.append(17*a+b)
    if syms[0]!=256: fails.append((pg,'pilot',syms[0]))
    page_index=syms[1]+257*syms[2]
    obs=syms[3:]
    # BW repair e=4
    A=[]; bb=[]
    for xi,y in zip(range(1,33),obs):
        A.append([pow(xi,k,p) for k in range(28)] + [(-y*pow(xi,k,p))%p for k in range(4)])
        bb.append((y*pow(xi,4,p))%p)
    sol=solve_mod(A,bb,32)
    if sol is None:
        fails.append((pg,'BW_none',page_index)); continue
    Q=sol[:28]; e=sol[28:]; E=[e[0],e[1],e[2],e[3],1]
    P,rem=pdivmod(Q,E)
    matches=sum(1 for xi,y in zip(range(1,33),obs) if peval(P,xi)==y)
    if rem!=[0] or len(P)>24 or matches<28:
        fails.append((pg,'BWbad',page_index,len(P),matches,rem[:3])); continue
    P=P+[0]*(24-len(P))
    if page_index in pages: fails.append((pg,'dupidx',page_index))
    pages[page_index]=P
    if pg%100==0: print('pg',pg,'idx',page_index,'matches',matches,'elapsed',round(time.time()-t0,1),flush=True)
print('done pages',len(pages),'indices minmax',min(pages),max(pages),'missing',[i for i in range(980) if i not in pages][:10],'fails',len(fails))
print('fails sample',fails[:20])
print('elapsed',time.time()-t0)
# build stream
allcoeff=[]
for i in range(980): allcoeff.extend(pages[i])
print('total coeffs',len(allcoeff),'min/max',min(allcoeff),max(allcoeff),'count256',allcoeff.count(256))
raw=bytes(allcoeff)
print('raw len',len(raw),'first64',raw[:64].hex())
trim=raw[:23514]
try:
    dec=zlib.decompress(trim)
    print('ZLIB OK len',len(dec),'preview',dec[:200])
    open('scratch/61/decompressed.bin','wb').write(dec)
except Exception as e:
    print('zlib err',e)
    # try offsets/length variants
    for off in range(0,8):
        try:
            dec=zlib.decompress(raw[:23514+off]); print('OK off',off,len(dec))
        except Exception as e2: pass
json.dump({str(k):v for k,v in pages.items()},open('scratch/61/pages.json','w'))
