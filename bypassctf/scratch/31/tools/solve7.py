import sys, json, struct, hashlib, itertools
from collections import Counter
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/31/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/scratch/31/data/archive.bin')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/31/state.json'))
cs = lib.parse(lib.decrypt(byseq, 7, '\n'.join(state['6']).encode(), b'BA'))

# ---------- record 0: Transposed Bitplanes ----------
card = json.loads(cs[0][1]['card.json'])
samples = card['samples']; size = card['size']
print('nsamples', len(samples), 'size', size, 'planes', card['planes'])
perm = [None]*8; mask = [None]*8
for j in range(8):
    best = None
    for i in range(8):
        c = Counter(((s >> i) & 1) ^ ((e >> j) & 1) for s, e in samples)
        v, cnt = c.most_common(1)[0]
        if best is None or cnt > best[0]: best = (cnt, i, v)
    perm[j] = best[1]; mask[j] = best[2]
print('perm', perm, 'perm ok', sorted(perm) == list(range(8)), 'mask', mask, hex(sum(m<<j for j, m in enumerate(mask))))
errs = []
for s, e in samples:
    errs.append(sum(1 for j in range(8) if ((e >> j) & 1) != (((s >> perm[j]) & 1) ^ mask[j])))
print('sample error dist', Counter(errs))
# decode planes
planes = []
for j in range(8):
    data = cs[0][1][f'planes/{j}.rle']
    bits = []
    p = 0
    while p < len(data):
        bit = data[p]; cnt = struct.unpack('<I', data[p+1:p+5])[0]; p += 5
        bits.extend([bit]*cnt)
    planes.append(bits)
    print('plane', j, 'runs', 'total bits', len(bits), 'first bits', bits[:8])
L = min(len(b) for b in planes)
print('min plane len', L, 'size', size, 'size*8', size*8)
nbytes = size
src = bytearray()
for k in range(nbytes):
    E = 0
    for j in range(8): E |= (planes[j][k] & 1) << j
    S = 0
    for j in range(8):
        bit = ((E >> j) & 1) ^ mask[j]
        if bit: S |= 1 << perm[j]
    src.append(S)
print('src len', len(src), 'sha', hashlib.sha256(bytes(src)).hexdigest(), 'target', card['archive_sha256'], hashlib.sha256(bytes(src)).hexdigest() == card['archive_sha256'])
ans0 = bytes(src[256:256+48]).decode('ascii', errors='replace')
print('ans0:', ans0)

# ---------- record 1: Masked Parity Volume ----------
ob = json.loads(cs[1][1]['observations.json'])
probes = ob['probes']; target = ob['target']; sha = ob['answer_sha256']
print('nprobes', len(probes), 'ntarget', len(target))
best = None
for perm in itertools.permutations(range(7)):
    mask = []; score = 0
    for j in range(7):
        c = Counter(o[perm[j]] ^ e[j] for o, e in probes)
        v, cnt = c.most_common(1)[0]
        mask.append(v); score += cnt
    if best is None or score > best[0]: best = (score, perm, mask)
score, perm, mask = best
print('volume best score', score, 'of', len(probes)*7, 'perm', perm, 'mask', mask)
# check which probes have a bad byte
bads = []
for k, (o, e) in enumerate(probes):
    ok = sum(1 for j in range(7) if (o[perm[j]] ^ mask[j]) == e[j])
    if ok != 7: bads.append((k, 7-ok))
print('bad probes', len(bads), bads[:10])
# decode targets
out = []
for row in target:
    orig = [None]*7
    for j in range(7):
        if row[j] is not None: orig[perm[j]] = row[j] ^ mask[j]
    # orig[6] = XOR of orig[0..5]
    data = orig[:6]
    if None in data:
        # recover from parity
        idx = data.index(None)
        if orig[6] is not None:
            data[idx] = orig[6] ^ 0
            for k2 in range(6):
                if k2 != idx: data[idx] ^= data[k2]
        else:
            print('cannot recover', row)
    if orig[6] is None:
        orig[6] = 0
        for v in data: orig[6] ^= v
    out.extend(data)
msg = bytes(out)
print('msg', msg, 'sha', hashlib.sha256(msg).hexdigest() == sha)
ans1 = msg.decode('ascii', errors='replace')
print('ans1:', ans1)
if hashlib.sha256(bytes(src)).hexdigest() == card['archive_sha256']:
    state['7'] = [ans0, ans1]
    json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/31/state.json', 'w'))
    try:
        c2 = lib.parse(lib.decrypt(byseq, 8, '\n'.join(state['7']).encode(), b'BA'))
        print('SEQ8 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
    except Exception as e:
        print('seq8 FAIL', repr(e))
