import re,json,itertools
from collections import Counter,defaultdict
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_052.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
cp=obj[0]['json']; sv=obj[1]['json']
print("valid_ranges",sv['valid_ranges'],"limit",sv['limit'])
ties=cp['ties']; scales=cp['scales']; vpf=cp['valid_per_frame']
byf=defaultdict(list)
for t in ties: byf[t['frame']].append(t)
def variants():
    # permutation and signs: return (p0, p1, sgn0, sgn1)
    for p in [(0,1),(1,0)]:
        for s0 in (1,-1):
            for s1 in (1,-1):
                yield (p[0],p[1],s0,s1)
def trans(local,s,var,t=(0,0)):
    p0,p1,s0,s1=var
    return (s*s0*local[p0]+t[0], s*s1*local[p1]+t[1])
best_models={}
for frame,ts in byf.items():
    best=None
    counts=[]
    for s in scales:
        for var in variants():
            for anchor in ts:
                t=(anchor['global'][0]-s*var[2]*anchor['local'][var[0]],
                   anchor['global'][1]-s*var[3]*anchor['local'][var[1]])
                inl=[x['id'] for x in ts if trans(x['local'],s,var,t)==tuple(x['global'])]
                counts.append((len(inl),s,var,t,tuple(sorted(inl))))
    counts.sort(key=lambda z:-z[0])
    print("FRAME",frame,"top counts")
    seen=set()
    for c in counts[:15]:
        if c[1:] in seen: continue
        seen.add(c[1:]); print("  ",c[0],c[1],c[2],c[3],"inl",c[4])
    # choose max
    best=counts[0]
    best_models[frame]=best
print("chosen")
for f,b in best_models.items(): print(f,b)
# station global coords
stations=sv['stations']
def trans_local(frame,local):
    cnt,s,var,t,inl=best_models[frame]
    p0,p1,s0,s1=var
    return (s*s0*local[p0]+t[0], s*s1*local[p1]+t[1])
gs=[]
for st in stations:
    g=trans_local(st['frame'],st['local'])
    gs.append((st['id'],st['frame'],g,st['square_range']))
print("n stations",len(gs),"sample global+range")
for q in gs[:10]: print(q)
# derive beacon candidates from pair linear equations: x^2+y^2 -2gx X -2gy Y = R - gx^2-gy^2
# Let a=-2gx, b=-2gy, c=R-gx^2-gy^2. Circle: X^2+Y^2 + a X + b Y = c.
# subtract i,j: (a_i-a_j) X + (b_i-b_j) Y = c_i - c_j.
rows=[]
for sid,fr,(gx,gy),R in gs:
    a=-2*gx; b=-2*gy; c=R-gx*gx-gy*gy
    rows.append((sid,fr,gx,gy,R,a,b,c))
def count_matches(X,Y):
    return [sid for sid,fr,gx,gy,R,a,b,c in rows if (gx-X)**2+(gy-Y)**2==R]
cands=Counter(); cand_pairs={}
for i,j in itertools.combinations(range(len(rows)),2):
    _,_,_,_,_,a1,b1,c1=rows[i]; _,_,_,_,_,a2,b2,c2=rows[j]
    det=a1*b2-a2*b1
    if det==0: continue
    # a1 X + b1 Y = c1 - c2? No: a1 X + b1 Y = c1 and a2 X+b2Y=c2
    # Solve
    nx=c1*b2-c2*b1; ny=a1*c2-a2*c1
    if nx%det or ny%det: continue
    X=nx//det; Y=ny//det
    if -2048<=X<=2048 and -2048<=Y<=2048:
        cands[(X,Y)]+=1
print("candidate integer points count",len(cands))
top=cands.most_common(20)
print("top candidates by pair count",top)
for (X,Y),pc in top[:10]:
    ms=count_matches(X,Y)
    print("BEACON",X,Y,"paircount",pc,"matches",len(ms),"sample",ms[:5],ms[:len(ms)])
