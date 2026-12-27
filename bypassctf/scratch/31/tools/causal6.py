import sys, json, itertools, zlib
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/31/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/scratch/31/data/archive.bin')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/31/state.json'))
cs = lib.parse(lib.decrypt(byseq, 6, '\n'.join(state['5']).encode(), b'BA'))
ch = json.loads(cs[0][1]['chronology.json'])
events = ch['events']; prec = ch['precedence']; groups = ch['groups']; crc_target = ch['order_crc32']
print('events', len(events), 'prec', len(prec), 'groups', len(groups), 'crc', crc_target)
targets = {}; sources = {}
for a, b in prec: targets.setdefault(a, []).append(b); sources.setdefault(b, []).append(a)
cand = []
for gi, g in enumerate(groups):
    mem = sorted(g['members']); S = g['slot_sum']; W = g['weighted']
    cs_ = []
    for p in itertools.permutations(range(24), 4):
        if sum(p) == S and sum((i+1)*p[i] for i in range(4)) == W: cs_.append(p)
    cand.append(cs_)
    print('group', gi, 'S', S, 'W', W, 'cands', len(cs_))
pos = {}; used = set(); sols = []
def ok_prec(e, v):
    for b in targets.get(e, []):
        if b in pos and not (v < pos[b]): return False
    for a in sources.get(e, []):
        if a in pos and not (pos[a] < v): return False
    return True
def dfs(gi):
    if len(sols) > 3: return
    if gi == len(groups):
        order = sorted(events, key=lambda e: pos[e])
        s = ','.join(order)
        if zlib.crc32(s.encode()) & 0xffffffff == crc_target: sols.append(s)
        return
    mem = sorted(groups[gi]['members'])
    for p in cand[gi]:
        if any(v in used for v in p): continue
        ok = True
        for e, v in zip(mem, p):
            if not ok_prec(e, v): ok = False; break
        if not ok: continue
        for e, v in zip(mem, p): pos[e] = v; used.add(v)
        dfs(gi+1)
        for e, v in zip(mem, p): del pos[e]; used.discard(v)
dfs(0)
print('solutions', len(sols))
for s in sols: print(s)
if sols:
    json.dump({'ans0': sols[0]}, open('/home/thinh/ctf/bypassctf/scratch/31/tools/causal6_ans.json', 'w'))
