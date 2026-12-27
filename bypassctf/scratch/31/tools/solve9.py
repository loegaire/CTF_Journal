import sys, json, itertools, hashlib, random
from collections import defaultdict
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/31/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/scratch/31/data/archive.bin')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/31/state.json'))
cs = lib.parse(lib.decrypt(byseq, 9, '\n'.join(state['8']).encode(), b'BA'))

# ---------- record 0: Twofold Inventory ----------
inv = json.loads(cs[0][1]['inventory.json'])
items = inv['items']; tm = inv['total_mass']; tf = inv['total_flux']; cc = inv['class_counts']
print('nitems', len(items), 'class_counts', cc, 'total_mass', tm, 'total_flux', tf)
bycls = defaultdict(list)
for it in items: bycls[it['class']].append(it)
subs = {}
for c in range(len(cc)):
    arr = bycls[c]; k = cc[c]; lst = []
    for comb in itertools.combinations(arr, k):
        lst.append((sum(x['mass'] for x in comb), sum(x['flux'] for x in comb), tuple(sorted(x['id'] for x in comb))))
    subs[c] = lst
    print('class', c, 'n', len(arr), 'choose', k, 'subsets', len(lst))
left = []
for a in subs[0]:
    for b in subs[1]:
        left.append((a[0]+b[0], a[1]+b[1], a[2]+b[2]))
right = {}
for a in subs[2]:
    for b in subs[3]:
        for c in subs[4]:
            key = (a[0]+b[0]+c[0], a[1]+b[1]+c[1])
            right[key] = a[2]+b[2]+c[2]
print('left', len(left), 'right', len(right))
sols = []
for (m, f, ids) in left:
    key = (tm - m, tf - f)
    if key in right: sols.append(tuple(sorted(ids + right[key])))
print('solutions', len(sols), sols[:2])
ans0 = ','.join(sorted(sols[0]))
print('ans0:', ans0)

# ---------- record 1: Signed Road Register ----------
ob = json.loads(cs[1][1]['observations.json'])
cons = ob['constraints']; target_sha = ob['answer_sha256']
adj = defaultdict(list); stations = set()
for a, b, off in cons:
    adj[a].append((b, off)); adj[b].append((a, -off)); stations.add(a); stations.add(b)
stations = sorted(stations)
print('nstations', len(stations), 'ncons', len(cons))
random.seed(1234)
def attempt():
    root = random.choice(stations)
    pos = {root: 0}
    seen = {root}; q = [root]
    while q:
        u = q.pop()
        nb = adj[u][:]; random.shuffle(nb)
        for v, off in nb:
            if v not in seen:
                seen.add(v); pos[v] = pos[u] + off; q.append(v)
    return pos
found = None
for it in range(50000):
    pos = attempt()
    if len(pos) != len(stations): continue
    sat = sum(1 for a, b, off in cons if pos[b] - pos[a] == off)
    if sat == len(cons) - 6:
        s = ','.join(sorted(stations, key=lambda x: pos[x]))
        if hashlib.sha256(s.encode()).hexdigest() == target_sha:
            found = s; print('answer found at iter', it); break
print('ans1:', found)
if found:
    state['9'] = [ans0, found]
    json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/31/state.json', 'w'))
    try:
        c2 = lib.parse(lib.decrypt(byseq, 10, '\n'.join(state['9']).encode(), b'BA'))
        print('SEQ10 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
    except Exception as e:
        print('seq10 FAIL', repr(e))
