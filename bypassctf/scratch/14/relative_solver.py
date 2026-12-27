import re, json, itertools
from collections import Counter, defaultdict
html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_020.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js1=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
d={it['name']:it['json'] for it in js1}
rc=d['relative-control.json']; br=d['beacon-ranges.json']
ties=rc['ties']; frames=rc['frames']; scales=rc['scales']; bounds=br['bounds']
print("scales",scales,"bounds",bounds)

# signed permutation representations: tuple of (perm, signs): out[i] = signs[i]*l[perm[i]]
perms=list(itertools.permutations(range(3)))
signs=list(itertools.product([1,-1],repeat=3))
sperms=[(p,sg) for p in perms for sg in signs]
def apply_sp(l,p,sg): return tuple(sg[i]*l[p[i]] for i in range(3))
def apply_T(T,l):
    s,p,sg,t=T
    v=apply_sp(l,p,sg)
    return tuple(s*v[i]+t[i] for i in range(3))

# group ties by unordered frame pair
pairs=defaultdict(list)
for tt in ties:
    key=tuple(sorted((tt['a'],tt['b'])))
    pairs[key].append(tt)
print("pairs", {k:len(v) for k,v in pairs.items()})

def find_transform(unknown, known_map, tlist):
    # known_map: dict frame->transform or None for F0 identity
    # returns list of (count, s, perm, signs, t)
    cands=[]
    for s in scales:
        for p,sg in sperms:
            offs=Counter()
            for tt in tlist:
                # known point global
                if tt['a']==unknown:
                    # b known
                    bglob=apply_T(known_map[tt['b']], tt['b_local']) if known_map.get(tt['b']) else tuple(tt['b_local'])
                    # s*sp(a_local)+t = bglob -> t = bglob - s*sp(a_local)
                    v=apply_sp(tt['a_local'],p,sg)
                    t=tuple(bglob[i]-s*v[i] for i in range(3))
                else:
                    aglob=apply_T(known_map[tt['a']], tt['a_local']) if known_map.get(tt['a']) else tuple(tt['a_local'])
                    v=apply_sp(tt['b_local'],p,sg)
                    t=tuple(aglob[i]-s*v[i] for i in range(3))
                offs[t]+=1
            for t,cnt in offs.items():
                if cnt>=rc['genuine_per_pair']:
                    cands.append((cnt,s,p,sg,t))
    # dedupe
    seen=set(); out=[]
    for c in sorted(cands, key=lambda z:-z[0]):
        key=(c[1],c[2],c[3],c[4])
        if key in seen: continue
        seen.add(key); out.append(c)
    return out

known={'F0':(1,(0,1,2),(1,1,1),(0,0,0))}
# order: F0-F1, F0-F3 first
for unknown, anchor in [('F1','F0'),('F3','F0')]:
    tlist=pairs[tuple(sorted((anchor,unknown)))]
    cs=find_transform(unknown, known, tlist)
    print(f"=== {unknown} vs {anchor}: {len(cs)} candidates")
    for c in cs[:10]: print("  count",c[0],"s",c[1],"perm",c[2],"signs",c[3],"t",c[4])
    if cs:
        cnt,s,p,sg,t=cs[0]
        known[unknown]=(s,p,sg,t)
print("known after anchors",known)

# remaining frames F2, F4: use pairs with known anchors
for unknown, anchor in [('F2','F1'),('F4','F1')]:
    tlist=pairs[tuple(sorted((anchor,unknown)))]
    cs=find_transform(unknown, known, tlist)
    print(f"=== {unknown} vs {anchor}: {len(cs)} candidates")
    for c in cs[:10]: print("  count",c[0],"s",c[1],"perm",c[2],"signs",c[3],"t",c[4])
    if cs:
        cnt,s,p,sg,t=cs[0]
        known[unknown]=(s,p,sg,t)
print("all known:")
for f in frames: print(f, known.get(f))
# cross-validate other pairs: count exact ties under transforms; list corrupted
print("=== validation all pairs ===")
allbad=[]
for key,tlist in sorted(pairs.items()):
    good=[]; bad=[]
    for tt in tlist:
        ga=apply_T(known[tt['a']], tt['a_local']) if tt['a']!='F0' else tuple(tt['a_local'])
        gb=apply_T(known[tt['b']], tt['b_local']) if tt['b']!='F0' else tuple(tt['b_local'])
        (good if ga==gb else bad).append(tt['id'])
    print(key,"good",len(good),"bad",len(bad),bad)
    allbad+=bad
print("total bad",len(allbad))
print("bad sorted",sorted(allbad))
