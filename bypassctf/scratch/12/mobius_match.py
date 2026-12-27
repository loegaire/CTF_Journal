import json, random, itertools, sys
P = 2147483647

def cr(a,b,c,d):
    num = (a-c)*(b-d) % P
    den = (a-d)*(b-c) % P
    if den == 0: return None
    return num * pow(den, -1, P) % P

def canon(vals):
    a,b,c,d = vals
    r = cr(a,b,c,d)
    if r is None: return None
    cand = [r]
    inv = lambda x: pow(x,-1,P) if x%P else None
    for f in ( lambda r: 1-r, lambda r: inv(r), lambda r: inv((1-r)%P),
               lambda r: (r-1)*inv(r)%P if r%P else None,
               lambda r: r*inv((r-1)%P)%P if (r-1)%P else None ):
        x = f(r)
        if x is not None: cand.append(x)
    # orbit should have 6 values; if degenerate fewer
    return min(cand), r

def mobius_from_3(pairs):
    # pairs: [(x,y)] x->y. solve for a,b,c,d: [x,1,-y*x,-y]
    rows=[]
    for x,y in pairs:
        rows.append([x%P, 1, (-y*x)%P, (-y)%P])
    r0,r1,r2 = rows
    def det3(m):
        return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
               -m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
               +m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0])) % P
    c0 = det3([[r0[1],r0[2],r0[3]],[r1[1],r1[2],r1[3]],[r2[1],r2[2],r2[3]]])
    c1 = -det3([[r0[0],r0[2],r0[3]],[r1[0],r1[2],r1[3]],[r2[0],r2[2],r2[3]]])
    c2 = det3([[r0[0],r0[1],r0[3]],[r1[0],r1[1],r1[3]],[r2[0],r2[1],r2[3]]])
    c3 = -det3([[r0[0],r0[1],r0[2]],[r1[0],r1[1],r1[2]],[r2[0],r2[1],r2[2]]])
    v=[c0%P,c1%P,c2%P,c3%P]
    if all(t%P==0 for t in v): return None
    return tuple(v)

def apply_mob(M,x):
    a,b,c,d=M
    den=(c*x+d)%P
    if den==0: return None
    return (a*x+b)%P * pow(den,-1,P)%P

def find_map(S0,S1,trials=4000,seed=1):
    rng=random.Random(seed)
    S0=list(S0); S1=list(S1)
    set1=set(S1)
    # build canon -> tuple for S1 with sampling
    m1={}
    cnt=0
    while cnt<trials:
        t=tuple(rng.sample(S1,4))
        c=canon(t)
        if c is None: continue
        m1.setdefault(c[0],t); cnt+=1
    best=None
    tried=0
    for _ in range(trials):
        t0=tuple(rng.sample(S0,4))
        c=canon(t0)
        if c is None: continue
        if c[0] not in m1: continue
        t1=m1[c[0]]
        tried+=1
        for perm in itertools.permutations(t1):
            pairs=list(zip(t0,perm))
            M=mobius_from_3(pairs[:3])
            if M is None: continue
            if apply_mob(M,pairs[3][0])!=pairs[3][1]: continue
            hits=sum(1 for x in S0 if apply_mob(M,x) in set1)
            if best is None or hits>best[0]:
                best=(hits,M)
                print("candidate hits",hits,"M",M, file=sys.stderr)
            if hits==64: break
        if best and best[0]==64: break
    return best

if __name__=="__main__":
    d=json.load(open('/home/thinh/ctf/bypassctf/scratch/12/extracted/quarantine_receipts.json'))
    S=[set(dec['tickets']) for dec in d['dispatchers']]
    for i in range(len(S)): assert len(S[i])==72, (i,len(S[i]))
    for (i,j) in [(0,1),(0,2),(1,2)]:
        hits,M=find_map(S[i],S[j])
        print(f"{i}->{j}: hits={hits} M={M}")
