import json, itertools, random, zlib
d=json.load(open('scratch/archive/folio12.json'))
c=d['cryptograms'][0]; obs={o['name']:o['json'] for o in c['observations']}
cal=obs['calibration.json']; cap=obs['capture.json']
p=cal['modulus']; labels=cal['channel_labels']; samples=cal['samples']
alphabet=cap['alphabet']; init_fb=cap['initial_feedback']; blocks=cap['blocks']; want_crc=cap['crc32']
print('p',p,'labels',len(labels),'samples',len(samples),'alphabet len',len(alphabet),'blocks',len(blocks),'init_fb',init_fb,'crc',want_crc)
# 1. recover export permutation from label comparisons (best of 720)
best=(0,None,None)
for perm in itertools.permutations(range(6)):
    good=[]
    for idx,rec in enumerate(labels):
        exp=[rec['canonical'][perm[j]] for j in range(6)]
        if exp==rec['exported']: good.append(idx)
    if len(good)>best[0]: best=(len(good),perm,good)
print('label perm best',best)
perm=best[1]; good_labels=best[2]
# inverse perm: canonical[k] = exported[j] where perm[j]=k
invp=[0]*6
for j,k in enumerate(perm): invp[k]=j
print('perm',perm,'invp',invp,'label good count',len(good_labels),'bad labels',[i for i in range(len(labels)) if i not in good_labels])
# 2. recover affine map y = M x + b over F31 from samples, 27 good
def solvefl(A,b,p):
    N=len(A); M=[A[i][:]+[b[i]%p] for i in range(N)]
    for col in range(N):
        pv=next((i for i in range(col,N) if M[i][col]%p),None)
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        inv=pow(M[col][col],-1,p); M[col]=[(v*inv)%p for v in M[col]]
        for i in range(N):
            if i!=col and M[i][col]%p:
                f=M[i][col]; M[i]=[(M[i][j]-f*M[col][j])%p for j in range(N+1)]
    return [M[i][N] for i in range(N)]
def canon_y(sample):
    e=sample['exported']
    return [e[invp[k]]%p for k in range(6)]
def fit_from(ids):
    A=[]; bb=[]
    for idx in ids:
        x=[v%p for v in samples[idx]['stimulus']]; y=canon_y(samples[idx])
        for r in range(6):
            row=[0]*42
            for cc in range(6): row[r*6+cc]=x[cc]
            row[36+r]=1
            A.append(row); bb.append(y[r])
    sol=solvefl(A,bb,p)
    if sol is None: return None
    M=[sol[r*6:(r+1)*6] for r in range(6)]; b=sol[36:42]
    return M,b
def pred(M,b,x):
    return [(sum(M[r][cc]*x[cc] for cc in range(6))+b[r])%p for r in range(6)]
random.seed(0)
found=None
for trial in range(20000):
    ids=random.sample(range(len(samples)),7)
    res=fit_from(ids)
    if res is None: continue
    M,b=res
    good=[]
    for idx,s in enumerate(samples):
        x=[v%p for v in s['stimulus']]
        if pred(M,b,x)==canon_y(s): good.append(idx)
    if len(good)==27:
        print('affine found trial',trial,'good',len(good),'bad',[i for i in range(len(samples)) if i not in good])
        found=(M,b,good); break
if not found: print('AFFINE NOT FOUND'); raise SystemExit
M,b,good=found
badids=[samples[i]['id'] for i in range(len(samples)) if i not in good]
print('M',M,'b',b)
print('bad IDs',badids)
# invert M mod 31
def invmat(A):
    n=len(A); W=[row[:]+[1 if i==j else 0 for j in range(n)] for i,row in enumerate(A)]
    for col in range(n):
        pv=next((i for i in range(col,n) if W[i][col]%p),None)
        if pv is None: return None
        W[col],W[pv]=W[pv],W[col]
        inv=pow(W[col][col],-1,p); W[col]=[(v*inv)%p for v in W[col]]
        for i in range(n):
            if i!=col and W[i][col]%p:
                f=W[i][col]; W[i]=[(W[i][j]-f*W[col][j])%p for j in range(2*n)]
    return [row[n:] for row in W]
Mi=invmat(M)
print('M invertible',Mi is not None)
if Mi is None: raise SystemExit
def inv_affine(y):
    yb=[(y[r]-b[r])%p for r in range(6)]
    return [sum(Mi[r][cc]*yb[cc] for cc in range(6))%p for r in range(6)]
# 3. decrypt capture blocks
fb=init_fb[:]
plain_syms=[]
for bi,e in enumerate(blocks):
    e=[v%p for v in e]
    canon=[e[invp[k]] for k in range(6)]
    inp=inv_affine(canon)
    pt=[(inp[r]-fb[r])%p for r in range(6)]
    plain_syms+=pt
    fb=canon
msg=''.join(alphabet[v] for v in plain_syms)
print('plaintext',msg)
crc=zlib.crc32(msg.encode())&0xffffffff
print('crc',crc,'want',want_crc,'match',crc==want_crc)
ans=msg+'|'+','.join(sorted(badids))
print('ANSWER',ans)
if crc==want_crc:
    open('scratch/archive/rec12_0_answer.txt','w').write(ans)
