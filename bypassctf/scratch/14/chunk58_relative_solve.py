import re,json,itertools,random
from collections import Counter,defaultdict
from fractions import Fraction
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_058.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
d={e['name']:e['json'] for e in obj}
rc=d['relative-control.json']; br=d['beacon-ranges.json']
ties=rc['ties']; frames=rc['frames']; scales=rc['scales']; bounds=br['bounds']
perms=list(itertools.permutations(range(3))); signs=list(itertools.product([1,-1],repeat=3))
sperms=[(p,sg) for p in perms for sg in signs]
def apply_sp(l,p,sg): return tuple(sg[i]*l[p[i]] for i in range(3))
def apply_T(T,l):
    s,p,sg,t=T; v=apply_sp(l,p,sg); return tuple(s*v[i]+t[i] for i in range(3))
pairs=defaultdict(list)
for tt in ties: pairs[tuple(sorted((tt['a'],tt['b'])))].append(tt)
def find_transform(unknown, known_map, tlist):
    cands=[]
    for s in scales:
        for p,sg in sperms:
            offs=Counter()
            for tt in tlist:
                if tt['a']==unknown:
                    other=tt['b']; B=Tglobal(known_map,other,tt['b_local'])
                    v=apply_sp(tt['a_local'],p,sg)
                    t=tuple(B[i]-s*v[i] for i in range(3))
                elif tt['b']==unknown:
                    other=tt['a']; A=Tglobal(known_map,other,tt['a_local'])
                    v=apply_sp(tt['b_local'],p,sg)
                    t=tuple(A[i]-s*v[i] for i in range(3))
                else: continue
                offs[t]+=1
            for t,cnt in offs.items():
                if cnt>=rc['genuine_per_pair']:
                    cands.append((cnt,s,p,sg,t))
    seen=set(); out=[]
    for c in sorted(cands,key=lambda z:-z[0]):
        key=(c[1],c[2],c[3],c[4])
        if key in seen: continue
        seen.add(key); out.append(c)
    return out
def Tglobal(known_map,f,local):
    if f in known_map: return apply_T(known_map[f],local)
    raise KeyError(f)
known={'F0':(1,(0,1,2),(1,1,1),(0,0,0))}
for unknown,anchor in [('F1','F0'),('F3','F0'),('F2','F1'),('F4','F1')]:
    tlist=pairs[tuple(sorted((anchor,unknown)))]
    cs=find_transform(unknown,known,tlist)
    print(f"=== {unknown} via {anchor}: {len(cs)} candidates")
    for c in cs[:10]: print("  ",c)
    assert cs, unknown
    # show if multiple top
    cnt,s,p,sg,t=cs[0]
    known[unknown]=(s,p,sg,t)
print("KNOWN")
for f in frames: print(f,known[f])
# validate ties all pairs
allbad=[]
for key,tlist in sorted(pairs.items()):
    good=[]; bad=[]
    for tt in tlist:
        ga=apply_T(known[tt['a']],tt['a_local']) if tt['a']!='F0' else tuple(tt['a_local'])
        gb=apply_T(known[tt['b']],tt['b_local']) if tt['b']!='F0' else tuple(tt['b_local'])
        (good if ga==gb else bad).append(tt['id'])
    print("pair",key,"good",len(good),"bad",len(bad),bad)
    allbad+=bad
# cross-check candidates for F2 via F3,F4 via F3/F4 maybe
allbad=sorted(allbad)
print("bad ties",len(allbad),allbad)
# stations to global
stations=br['stations']; G=[]
for st in stations:
    G.append(apply_T(known[st['frame']],st['local']) if st['frame']!='F0' else tuple(st['local']))
# solve linear system fractions
def solve_linear(A,bb):
    m=len(A); n=len(A[0])
    M=[[Fraction(A[i][j]) for j in range(n)]+[Fraction(bb[i])] for i in range(m)]
    piv=[]; r=0
    for c in range(n):
        pr=None
        for i in range(r,m):
            if M[i][c]!=0: pr=i; break
        if pr is None: continue
        M[r],M[pr]=M[pr],M[r]
        inv=1/M[r][c]; M[r]=[v*inv for v in M[r]]
        for i in range(m):
            if i!=r and M[i][c]!=0:
                f=M[i][c]; M[i]=[M[i][k]-f*M[r][k] for k in range(n+1)]
        piv.append(c); r+=1
        if r==m: break
    for i in range(r,m):
        if all(M[i][c]==0 for c in range(n)) and M[i][n]!=0: return None
    if len(piv)<n: return None
    x=[Fraction(0)]*n
    for i,c in enumerate(piv): x[c]=M[i][n]
    return x
def candidate_from(idx):
    A=[]; bb=[]
    for i in idx:
        g=G[i]; r=stations[i]['squared_range']; n=sum(c*c for c in g)
        A.append([-2*g[0],-2*g[1],-2*g[2],1]); bb.append(r-n)
    sol=solve_linear(A,bb)
    if sol is None: return None
    bx,by,bz,C=sol
    if bx.denominator!=1 or by.denominator!=1 or bz.denominator!=1: return None
    bx,by,bz=int(bx),int(by),int(bz)
    if C != bx*bx+by*by+bz*bz: return None
    if not all(bounds[0]<=v<=bounds[1] for v in (bx,by,bz)): return None
    return (bx,by,bz)
def matches(b):
    return [i for i,(st,g) in enumerate(zip(stations,G)) if (g[0]-b[0])**2+(g[1]-b[1])**2+(g[2]-b[2])**2==st['squared_range']]
cands=Counter()
rng=random.Random(1); allidx=list(range(len(G)))
for it in range(20000):
    idx=tuple(sorted(rng.sample(allidx,4)))
    c=candidate_from(idx)
    if c: cands[c]+=1
print("distinct candidate beacons",len(cands))
for b,cnt in cands.most_common(20):
    ms=matches(b)
    print("b",b,"freq",cnt,"nmatches",len(ms),sorted(stations[i]['id'] for i in ms))
# identify true
true=[(b,matches(b)) for b in cands if len(matches(b))==br['genuine_ranges']]
print("true candidates",[(b,len(ms)) for b,ms in true])
assert len(true)==1
b,ms=true[0]
genuine_ids=set(stations[i]['id'] for i in ms)
print("true beacon",b,"genuine",sorted(genuine_ids))
# count false beacon
for bb,cnt in cands.most_common(5):
    mset=set(stations[i]['id'] for i in matches(bb))
    print("candidate",bb,"n",len(mset),"overlap true",len(mset&genuine_ids))
# corrupt ranges: all not genuine
bad_ranges=sorted(st['id'] for st in stations if st['id'] not in genuine_ids)
print("bad ranges all-nongenuine",len(bad_ranges),bad_ranges)
# also altered only = neither true nor false
# find candidate with 15 matches
false_c=[ (bb,set(stations[i]['id'] for i in matches(bb))) for bb in cands if len(matches(bb))==15]
print("false candidates",[(bb,len(ms)) for bb,ms in false_c])
if false_c:
    fset=false_c[0][1]
    altered=sorted(st['id'] for st in stations if st['id'] not in genuine_ids and st['id'] not in fset)
    print("altered-only",len(altered),altered)
    bad_ranges_alt=sorted(genuine_ids.symmetric_difference(set(st['id'] for st in stations)) )  # no
    print("non-genuine = false+altered",len(false_c[0][1]|set(altered)))
ans=f"{b[0]},{b[1]},{b[2]}|"+",".join(allbad)+"|"+",".join(bad_ranges)
print("ANS with all non-genuine ranges:",ans)
open('relative58_answer.txt','w').write(ans)
# save alternative only altered
if false_c:
    open('relative58_alt_altered.txt','w').write(f"{b[0]},{b[1]},{b[2]}|"+",".join(allbad)+"|"+",".join(altered))
