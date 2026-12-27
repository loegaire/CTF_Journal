import sys, json, hashlib, itertools
from collections import Counter, defaultdict
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 41, '\n'.join(state['40']).encode(), b'PI'))

# ---- record 0: Twofold Inventory ----
inv = json.loads(cs[0][1]['inventory.json'])
items = inv['items']; tm = inv['total_mass']; tf = inv['total_flux']; cc = inv['class_counts']
bycls = defaultdict(list)
for it in items: bycls[it['class']].append(it)
# enumerate class subsets with exact counts
subs = {}
for c in range(len(cc)):
    arr = bycls[c]; k = cc[c]
    lst = []
    for comb in itertools.combinations(arr, k):
        m = sum(x['mass'] for x in comb); f = sum(x['flux'] for x in comb)
        lst.append((m, f, tuple(sorted(x['id'] for x in comb))))
    subs[c] = lst
    print('class', c, 'n', len(arr), 'choose', k, 'subsets', len(lst))
# split {0,1} vs {2,3,4}
left = []
for a in subs[0]:
    for b in subs[1]:
        left.append((a[0]+b[0], a[1]+b[1], a[2]+b[2]))
right = {}
dups = 0
for a in subs[2]:
    for b in subs[3]:
        for c in subs[4]:
            key = (a[0]+b[0]+c[0], a[1]+b[1]+c[1])
            ids = a[2]+b[2]+c[2]
            if key in right: dups += 1
            right[key] = ids
print('left', len(left), 'right', len(right), 'dup keys', dups)
sols = []
for (m, f, ids) in left:
    key = (tm - m, tf - f)
    if key in right:
        sols.append(tuple(sorted(ids + right[key])))
print('solutions', len(sols), sols[:3])
ids = sorted(sols[0])
print('nids', len(ids))
ans0 = ','.join(ids)
print('ans0:', ans0)

# ---- record 1: Lane Permutation ----
card = json.loads(cs[1][1]['card.json'])
cal = card['calibration']; faults = card['faults']; size = card['size']
N = len(cal)
pairs = []
for oh, eh in cal:
    pairs.append((bytes.fromhex(oh), bytes.fromhex(eh)))
best = {}
for j in range(8):
    cands = []
    for q in range(8):
        cnt = Counter(O[q] ^ E[j] for O, E in pairs)
        mask, c = cnt.most_common(1)[0]
        cands.append((c, q, mask))
    cands.sort(reverse=True)
    best[j] = cands
    print('col', j, 'top candidates', cands[:3])
perm = [best[j][0][1] for j in range(8)]
masks = [best[j][0][2] for j in range(8)]
counts = [best[j][0][0] for j in range(8)]
print('perm', perm, 'masks', [hex(m) for m in masks], 'counts', counts)
assert sorted(perm) == list(range(8))
# verify: which calibration pairs are wrong under model?
badpairs = []
for i, (O, E) in enumerate(pairs):
    ok = all((O[perm[j]] ^ masks[j]) == E[j] for j in range(8))
    if not ok: badpairs.append(i)
print('bad calibration idx', badpairs, 'n', len(badpairs), 'expected', faults)
# check per-column mismatch pair sets identical
for j in range(8):
    bad = [i for i, (O, E) in enumerate(pairs) if (O[perm[j]] ^ masks[j]) != E[j]]
    print(' col', j, 'bad', bad)
# reconstruct
lanes = [cs[1][1][f'lanes/{i}.bin'] for i in range(8)]
nw = len(lanes[0])
stream = bytearray()
for w in range(nw):
    O = bytearray(8)
    for j in range(8):
        O[perm[j]] = lanes[j][w] ^ masks[j]
    stream.extend(O)
print('stream len', len(stream), 'size', size)
stream = bytes(stream[:size])
print('sha', hashlib.sha256(stream).hexdigest(), 'target', card['archive_sha256'], hashlib.sha256(stream).hexdigest() == card['archive_sha256'])
ans1 = stream[256:256+48].decode('ascii')
print('ans1:', ans1)
state['41'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 42, '\n'.join(state['41']).encode(), b'PI'))
    print('SEQ42 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq42 FAIL', repr(e))
