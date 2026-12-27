import sys, json
from collections import Counter, defaultdict
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 40, '\n'.join(state['39']).encode(), b'PI'))
sr = json.loads(cs[1][1]['short-reads.json']); pr = json.loads(cs[1][1]['paired-reads.json'])
reads = sr['reads']; depth = sr['nominal_depth']; L = sr['length']; anchor = sr['anchor']; k = sr['k']
comp = str.maketrans('ACGT', 'TGCA')
def rc(s): return s.translate(comp)[::-1]
cnt = Counter(reads)
classes = defaultdict(int)
for r, c in cnt.items(): classes[min(r, rc(r))] += c
sel = {can: round(t/depth) for can, t in classes.items() if round(t/depth) > 0}
cls = sorted(sel); n = len(cls)
rem0 = [sel[c] for c in cls]
cidx = {c: i for i, c in enumerate(cls)}
print('L', L, 'nclasses', n, 'sum', sum(rem0))

# transitions: suffix-16 -> list of (class_idx, oriented window)
nxt = defaultdict(list)
for c, m in sel.items():
    i = cidx[c]
    nxt[c[:16]].append((i, c))
    r = rc(c)
    nxt[r[:16]].append((i, r))
# dedupe identical (i, window)
for v in nxt: nxt[v] = list(set(nxt[v]))

# bridge constraint maps: window w at pos p -> (delta, target window) at p+delta
cons = defaultdict(list)
for b in pr['bridges']:
    l, r, d = b['left'], b['right'], b['start_distance']
    cons[l].append((d, r)); cons[r].append((-d, l))
    cons[rc(r)].append((d, rc(l))); cons[rc(l)].append((-d, rc(r)))

anch = anchor
if anch not in set(cls) and rc(anch) not in sel:
    print('anchor class missing!')
# anchor class index: class c such that anch == c or anch == rc(c)
anchor_c = None
for c, m in sel.items():
    if anch == c or anch == rc(c): anchor_c = cidx[c]; break
print('anchor class', cls[anchor_c], 'anch==class?', anch == cls[anchor_c])

REM = [sel[c] for c in cls]
W = [None]*L
exp = [None]*L
sols = []
import time
t0 = time.time(); nodes = 0

def set_exp(pos, val, changes):
    if exp[pos] is not None:
        return exp[pos] == val
    exp[pos] = val; changes.append(pos); return True

def place(idx, w, changes):
    # check exp
    if exp[idx] is not None and exp[idx] != w: return False
    W[idx] = w
    ok = True
    for delta, target in cons.get(w, []):
        p = (idx + delta) % L
        if W[p] is not None:
            if W[p] != target: ok = False; break
        else:
            if not set_exp(p, target, changes): ok = False; break
    if not ok:
        for p in changes: exp[p] = None
        W[idx] = None
        return False
    return True

def unplace(idx, changes):
    for p in changes: exp[p] = None
    W[idx] = None

def dfs(i, v):
    global nodes
    nodes += 1
    if nodes % 2000000 == 0:
        print('nodes', nodes, 'time', time.time()-t0, flush=True)
    if i == L-1:
        if v == anchor[:16]:
            # verify all rem zero
            if all(x == 0 for x in REM):
                sols.append(''.join(W[j][0] for j in range(L)))
        return
    for (ci, w) in nxt.get(v, []):
        if REM[ci] <= 0: continue
        if w[:16] != v: continue
        pos = i+1
        if exp[pos] is not None and exp[pos] != w: continue
        REM[ci] -= 1
        changes = []
        if place(pos, w, changes):
            dfs(pos, w[1:])
        unplace(pos, changes)
        REM[ci] += 1
        if sols: return

# start: W_0 = anchor
if anchor_c is None:
    print('no anchor class'); sys.exit()
REM[anchor_c] -= 1
W[0] = anchor
changes0 = []
if not place(0, anchor, changes0):
    print('anchor placement conflict')
dfs(0, anchor[1:])
print('nodes', nodes, 'time', time.time()-t0, 'sols', len(sols))
for s in sols[:2]:
    print('len', len(s), 'start', s[:40], 'end', s[-30:])
    json.dump({'seq': s}, open('/home/thinh/ctf/bypassctf/scratch/16/tools/circ40.json', 'w'))
