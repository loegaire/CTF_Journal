import sys, json, struct, zlib, hashlib
from collections import Counter, defaultdict
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 56, '\n'.join(state['55']).encode(), b'PI'))

# ---------- record 0: Hidden Dendrite ----------
er = json.loads(cs[0][1]['echo-ranges.json'])
leaves = er['leaves']; reps = er['replicates']
print('leaves', len(leaves), 'nreplicates', len(reps))
bypair = defaultdict(list)
for a, b, h in reps: bypair[tuple(sorted((a, b)))].append(h)
print('pairs', len(bypair), 'reps per pair', Counter(len(v) for v in bypair.values()))
pairs = []
for (a, b), hs in bypair.items():
    c = Counter(hs).most_common()
    pairs.append((c[0][0], a, b, c[0][1]))
print('mode count dist', Counter(p[3] for p in pairs))
# validate ultrametric: check distinct merge heights via union-find
pairs.sort()
parent = {l: l for l in leaves}
members = {l: [l] for l in leaves}
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
merges = []
for h, a, b, cnt in pairs:
    ra, rb = find(a), find(b)
    if ra != rb:
        u = members[ra] + members[rb]
        parent[rb] = ra; members[ra] = u
        merges.append((h, sorted(u)))
print('merges', len(merges), 'expected', len(leaves)-1)
print('merges heights distinct', len(set(h for h, _ in merges)) == len(merges))
ans0 = ';'.join(f"{h}:" + ','.join(ms) for h, ms in merges)
print('ans0:', ans0[:300], '...')

# ---------- record 1: Differential Stream ----------
card = json.loads(cs[1][1]['card.json'])
print('card', card)
def decode_block(data):
    if len(data) < 12: return None
    seq, parent_crc, plen, crc = struct.unpack('>HIHI', data[:12])
    if len(data) != 12 + plen: return ('badlen', seq, parent_crc, plen, crc, len(data))
    stored = data[12:]
    plain = bytearray(); prev = 0
    for i, b in enumerate(stored):
        x = b ^ prev ^ ((parent_crc ^ (seq * 41)) & 0xff)
        plain.append(x); prev = x
    okcrc = (zlib.crc32(bytes(plain)) & 0xffffffff) == crc
    return ('ok' if okcrc else 'badcrc', seq, parent_crc, plen, crc, bytes(plain))
valid = {}
for k, v in cs[1][1].items():
    if not k.startswith('blocks/'): continue
    r = decode_block(v)
    print(k, r[0], 'seq', r[1], 'parent', hex(r[2]), 'len', r[3], 'crc', hex(r[4]))
    if r[0] == 'ok':
        valid.setdefault((r[1], r[2], r[4]), []).append(r[5])
# chain: start seq 0 with parent_crc 0
chain = []
cur_parent = 0
for seq in range(0, 100):
    found = None
    for (s, pc, crc), pls in valid.items():
        if s == seq and pc == cur_parent:
            found = (pc, crc, pls); break
    if found is None: break
    pc, crc, pls = found
    # all replicas should be identical plaintext
    plain = pls[0]
    assert all(p == plain for p in pls), ('replica mismatch', seq)
    chain.append((seq, crc, plain)); cur_parent = crc
print('chain length', len(chain), 'total bytes', sum(len(p) for _, _, p in chain))
stream = b''.join(p for _, _, p in chain)
print('size', card['size'], 'len', len(stream))
print('sha', hashlib.sha256(stream).hexdigest() == card['archive_sha256'])
print('crc stream', zlib.crc32(stream) & 0xffffffff, 'terminal', card['terminal_crc'])
ans1 = stream[256:256+48].decode('ascii')
print('ans1:', ans1)
if len(stream) == card['size'] and hashlib.sha256(stream).hexdigest() == card['archive_sha256']:
    state['56'] = [ans0, ans1]
    json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
    try:
        c2 = lib.parse(lib.decrypt(byseq, 57, '\n'.join(state['56']).encode(), b'PI'))
        print('SEQ57 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
    except Exception as e:
        print('seq57 FAIL', repr(e))
