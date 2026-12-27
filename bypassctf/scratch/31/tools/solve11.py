import sys, json, struct, zlib, hashlib
from collections import Counter, defaultdict
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/31/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/scratch/31/data/archive.bin')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/31/state.json'))
cs = lib.parse(lib.decrypt(byseq, 11, '\n'.join(state['10']).encode(), b'BA'))

# ---------- record 0: Fragment Pool ----------
ob = json.loads(cs[0][1]['observations.json'])
pages = ob['pages']; terminal = bytes.fromhex(ob['terminal']); sha = ob['answer_sha256']
print('nterminal', len(terminal))
frames_parts = defaultdict(dict); cnts = {}
for ph in pages:
    b = bytes.fromhex(ph)
    fid = struct.unpack('<I', b[0:4])[0]; idx = b[4]; count = b[5]; data = b[6:-4]; crc = struct.unpack('<I', b[-4:])[0]
    ok = (zlib.crc32(b[:-4]) & 0xffffffff) == crc
    if not ok: print('page crc bad', fid, idx)
    frames_parts[fid][idx] = data; cnts[fid] = count
print('nframes', len(frames_parts), 'counts', Counter(cnts.values()))
frames = {}
for fid, parts in frames_parts.items():
    count = cnts[fid]
    if len(parts) != count: print('frame', fid, 'missing fragments', sorted(parts), 'count', count)
    fr = b''.join(parts[i] for i in sorted(parts))
    frames[fid] = fr
    print('frame', hex(fid), 'len', len(fr))
# parse frames
parsed = {}
for fid, fr in frames.items():
    if len(fr) < 38: print('short frame', fid, len(fr)); continue
    seq = struct.unpack('<H', fr[0:2])[0]; parent = fr[2:14]; payload = fr[14:22]; digest = fr[22:34]; crc = struct.unpack('<I', fr[34:38])[0]
    dok = hashlib.blake2s(fr[0:22], digest_size=12).digest() == digest
    cok = (zlib.crc32(fr[0:34]) & 0xffffffff) == crc
    print('frame', hex(fid), 'seq', seq, 'parent', parent.hex(), 'payload', payload, 'digest ok', dok, 'crc ok', cok)
    parsed[seq] = (parent, payload, digest)
# chain
seqs = sorted(parsed)
print('seqs', seqs)
chain = []
prev_dig = bytes(12)
for s in seqs:
    parent, payload, digest = parsed[s]
    if s == seqs[0]:
        assert parent == bytes(12), 'first parent not zero'
    else:
        assert parent == prev_dig, 'parent mismatch at seq %d' % s
    chain.append(payload); prev_dig = digest
print('last digest', prev_dig.hex(), 'terminal', terminal.hex(), 'match', prev_dig == terminal)
msg = b''.join(chain)
print('msg', msg, 'sha ok', hashlib.sha256(msg).hexdigest() == sha)
ans0 = msg.decode('ascii', errors='replace')
print('ans0:', ans0)

# ---------- record 1: Fragmented Seating ----------
se = json.loads(cs[1][1]['seating.json'])
names = se['names']; cons = se['constraints']; n = len(names)
print('names', names)
N = len(names)
by = defaultdict(list)
for c in cons:
    by[c['a']].append(c); by[c['b']].append(c)
def check(pa, a, pb, b, c):
    k = c['kind']; v = c['value']
    if k == 'before': return pa < pb
    if k == 'distance': return abs(pa - pb) == v
    if k == 'parity': return (abs(pa - pb) % 2) == v
    if k == 'gap': return abs(pa - pb) >= v
    raise ValueError(k)
sol = []
pos = {}
def dfs(slot, used):
    if slot == N:
        # verify all
        for c in cons:
            if not check(pos[c['a']], c['a'], pos[c['b']], c['b'], c): return
        sol.append(tuple(names.index(x) for x in sorted(names, key=lambda nm: pos[nm])))
        return
    for i, nm in enumerate(names):
        if nm in used: continue
        pos[nm] = slot
        ok = True
        for c in by[nm]:
            other = c['b'] if c['a'] == nm else c['a']
            if other in pos and not check(pos[c['a']], c['a'], pos[c['b']], c['b'], c): ok = False; break
        if ok: dfs(slot+1, used | {nm})
        del pos[nm]
dfs(0, set())
print('solutions', len(sol))
if sol:
    order = [names[i] for i in sol[0]]
    ans1 = ','.join(order)
    print('ans1:', ans1)
    if len(sol) == 1 and ans0:
        state['11'] = [ans0, ans1]
        json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/31/state.json', 'w'))
        try:
            c2 = lib.parse(lib.decrypt(byseq, 12, '\n'.join(state['11']).encode(), b'BA'))
            print('SEQ12 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
        except Exception as e:
            print('seq12 FAIL', repr(e))
