import re, json, itertools, random
from collections import Counter, defaultdict
from fractions import Fraction
exec(open('/home/thinh/ctf/bypassctf/scratch/14/relative_solver.py').read().split("print(\"=== validation all pairs ===\")")[0])
# known transforms and stations ready
stations=br['stations']; bounds=br['bounds']; genuine=br['genuine_ranges']
def Tglobal(st):
    T=known[st['frame']]; return apply_T(T, st['local'])
G=[]
for st in stations:
    g=Tglobal(st); G.append(g)
for i,(st,g) in enumerate(zip(stations[:10],G[:10])):
    r=st['squared_range']; n=sum(c*c for c in g)
    print(i,st['id'],st['frame'],st['local'],'g',g,'r',r,'||g||2',n,'r-||g||2',r-n)
# check if r==||g||^2 for any
print("r==||g||^2 count",sum(1 for st,g in zip(stations,G) if st['squared_range']==sum(c*c for c in g)))
# Try fit r_i = ||g_i||^2 - 2 b.g_i + C with rational linear solve from 4 stations (exact)
def solve_linear(A,bb):
    # Gaussian elimination Fractions, square or overdetermined; returns solution or None
    m=len(A); n=len(A[0])
    M=[[Fraction(A[i][j]) for j in range(n)]+[Fraction(bb[i])] for i in range(m)]
    piv=[]; r=0
    for c in range(n):
        pr=None
        for i in range(r,m):
            if M[i][c]!=0: pr=i; break
        if pr is None: continue
        M[r],M[pr]=M[pr],M[r]
        inv=1/M[r][c]
        M[r]=[v*inv for v in M[r]]
        for i in range(m):
            if i!=r and M[i][c]!=0:
                f=M[i][c]
                M[i]=[M[i][k]-f*M[r][k] for k in range(n+1)]
        piv.append(c); r+=1
        if r==m: break
    for i in range(r,m):
        if all(M[i][c]==0 for c in range(n)) and M[i][n]!=0: return None
    if len(piv)<n: return None
    x=[Fraction(0)]*n
    for i,c in enumerate(piv): x[c]=M[i][n]
    return x
def candidate_from(idx):
    # unknowns bx,by,bz,C: equations -2 gx bx -2 gy by -2 gz bz + C = r - ||g||²
    A=[]; b=[]
    for i in idx:
        g=G[i]; r=stations[i]['squared_range']; n=sum(c*c for c in g)
        A.append([-2*g[0],-2*g[1],-2*g[2],1]); b.append(r-n)
    sol=solve_linear(A,b)
    if sol is None: return None
    bx,by,bz,C=sol
    if bx.denominator!=1 or by.denominator!=1 or bz.denominator!=1: return None
    bx,by,bz=int(bx),int(by),int(bz)
    if C != bx*bx+by*by+bz*bz: return None
    if not all(bounds[0]<=v<=bounds[1] for v in (bx,by,bz)): return None
    return (bx,by,bz,int(C))

def matches(b):
    cnt=[]; 
    for i,(st,g) in enumerate(zip(stations,G)):
        d=(g[0]-b[0])**2+(g[1]-b[1])**2+(g[2]-b[2])**2
        if d==st['squared_range']: cnt.append(i)
    return cnt

# sample many 4-subsets and count candidate beacons
cands=Counter(); cand_sets={}
rng=random.Random(1)
allidx=list(range(len(G)))
for it in range(20000):
    idx=tuple(sorted(rng.sample(allidx,4)))
    c=candidate_from(idx)
    if c: cands[c]+=1
print("distinct candidates",len(cands))
for b,cnt in cands.most_common(20):
    m=matches(b)
    print("b",b,"freq",cnt,"matches",len(m), sorted(stations[i]['id'] for i in m)[:20])
