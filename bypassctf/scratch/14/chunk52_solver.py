import re,json,itertools,zlib
from collections import Counter,defaultdict
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_052.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
# ---------------- Article 0 ----------------
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
cp=obj[0]['json']; sv=obj[1]['json']
byf=defaultdict(list)
for t in cp['ties']: byf[t['frame']].append(t)
variants=[(p0,p1,s0,s1) for p0,p1 in [(0,1),(1,0)] for s0 in (1,-1) for s1 in (1,-1)]
models={}
for frame,ts in byf.items():
    best=None
    for s in cp['scales']:
        for var in variants:
            p0,p1,s0,s1=var
            for anchor in ts:
                t=(anchor['global'][0]-s*s0*anchor['local'][p0],
                   anchor['global'][1]-s*s1*anchor['local'][p1])
                inl=[x['id'] for x in ts if (s*s0*x['local'][p0]+t[0], s*s1*x['local'][p1]+t[1])==tuple(x['global'])]
                if best is None or len(inl)>best[0]:
                    best=(len(inl),s,var,t,sorted(inl))
    print("frame",frame,"model",best)
    assert best[0]==cp['valid_per_frame']
    models[frame]=best
inliers=set()
for frame,b in models.items(): inliers.update(b[4])
corrupt_ctrl=sorted(t['id'] for t in cp['ties'] if t['id'] not in inliers)
print("corrupt controls",len(corrupt_ctrl),corrupt_ctrl)
def toglob(frame,local):
    _,s,var,t,_=models[frame]; p0,p1,s0,s1=var
    return (s*s0*local[p0]+t[0], s*s1*local[p1]+t[1])
rows=[]
for st in sv['stations']:
    gx,gy=toglob(st['frame'],st['local']); R=st['square_range']
    rows.append({'id':st['id'],'g':(gx,gy),'R':R,'a':-2*gx,'b':-2*gy,'c':R-gx*gx-gy*gy})
n=len(rows)
def matches(X,Y):
    return [r['id'] for r in rows if (r['g'][0]-X)**2+(r['g'][1]-Y)**2==r['R']]
beacons=Counter()
for i in range(n):
    ri=rows[i]; lines=[]
    for j in range(n):
        if j==i: continue
        rj=rows[j]
        A=ri['a']-rj['a']; B=ri['b']-rj['b']; C=ri['c']-rj['c']
        if A or B: lines.append((A,B,C))
    for jj,kk in itertools.combinations(range(len(lines)),2):
        A1,B1,C1=lines[jj]; A2,B2,C2=lines[kk]
        det=A1*B2-A2*B1
        if det==0: continue
        nx=C1*B2-C2*B1; ny=A1*C2-A2*C1
        if nx%det or ny%det: continue
        X=nx//det; Y=ny//det
        if -2048<=X<=2048 and -2048<=Y<=2048:
            beacons[(X,Y)]+=1
beacon=None
for (X,Y),pc in beacons.most_common():
    ms=matches(X,Y)
    if len(ms)==sv['valid_ranges']:
        print("beacon candidate",X,Y,"matches",len(ms),ms)
        beacon=(X,Y,ms); break
assert beacon
X,Y,gmatches=beacon
corrupt_ranges=sorted(r['id'] for r in rows if r['id'] not in set(gmatches))
print("corrupt ranges",len(corrupt_ranges),corrupt_ranges)
ans0=f"{X},{Y}|" + ",".join(corrupt_ctrl) + "|" + ",".join(corrupt_ranges)
open('broken_datum52_answer.txt','w').write(ans0)
print("ANS0 len",len(ans0),"head",ans0[:300])
# ---------------- Article 1 ----------------
obj2=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
j=obj2[0]['json']; W=j['width']; N=W*W
known={int(k):int(v) for k,v in j['known'].items()}; parities=j['parities']; checksum=j['checksum']
print("W",W,"N",N,"known",len(known),"parities",len(parities),"checksum",checksum)
unknown=[i for i in range(N) if i not in known]
uidx={c:k for k,c in enumerate(unknown)}
print("unknown count",len(unknown))
# Build GF(2) equations
eqs=[]
for p in parities:
    mask=0; rhs=p['parity']
    for c in p['cells']:
        if c in known:
            rhs ^= known[c]
        else:
            mask ^= 1 << uidx[c]
    eqs.append([mask,rhs])
# Gaussian elimination; choose lowest set bit as pivot
piv={}
consistent=True
for mask,rhs in eqs:
    m=mask; r=rhs
    while m:
        b=(m & -m).bit_length()-1
        if b in piv:
            pm,pr=piv[b]; m^=pm; r^=pr
        else:
            piv[b]=(m,r); break
    else:
        if r: consistent=False
print("consistent",consistent,"rank",len(piv),"unknowns",len(unknown))
# back substitution: piv[b] has lowest bit b and possibly higher bits; since lowest pivot bit b, equation bit_b = rhs xor sum higher bits
sol=[0]*len(unknown)
# process pivot bits descending
for b in sorted(piv.keys(), reverse=True):
    m,r=piv[b]
    # bit b an unknown var value; all other set bits > b already solved
    val=r
    mm=m & ~(1<<b)
    while mm:
        lb=(mm & -mm).bit_length()-1
        val ^= sol[lb]; mm &= mm-1
    sol[b]=val
full=[None]*N
for c,v in known.items(): full[c]=v
for k,c in enumerate(unknown): full[c]=sol[k]
assert all(v in (0,1) for v in full)
s=''.join(str(v) for v in full)
print("s len",len(s),"crc",zlib.crc32(s.encode())&0xffffffff,"match",(zlib.crc32(s.encode())&0xffffffff)==checksum)
print("answer",s)
open('parities52_answer.txt','w').write(s)
