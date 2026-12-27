import sys, json, struct, zlib, itertools, hashlib
from collections import defaultdict, Counter
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 44, '\n'.join(state['43']).encode(), b'PI'))

# ---------- record 0: Textile Codec ----------
files = cs[0][1]
cal = json.loads(files['codec-calibration.json']); card = json.loads(files['archive-card.json'])
init = [None]*len(cal['possible_characters'])
for w in cal['witnesses']:
    c = Counter(w['observations']).most_common(1)[0][0]; init[w['index']] = c
init = list(init)
assert all(x is not None for x in init) and len(set(init)) == len(init)
print('init table ok')

def decode_expand(rs, n=69):
    if len(rs) % 2: return None
    seq = []; total = 0
    for i in range(0, len(rs), 2):
        cnt, idx = rs[i], rs[i+1]
        if cnt == 0 or idx >= 95: return None
        total += cnt
        if total > n: return None
        seq.extend([idx]*cnt)
    if total != n: return None
    table = list(init); out = bytearray()
    for idx in seq:
        sym = table.pop(idx); table.insert(0, sym); out.append(sym)
    return bytes(out)

def bwt_solve(L, crc):
    n = len(L); cnt = [0]*256
    for c in L: cnt[c] += 1
    start = [0]*256; s = 0
    for c in range(256): start[c] = s; s += cnt[c]
    rank = [0]*256; LF = [0]*n
    for i, c in enumerate(L): LF[i] = start[c] + rank[c]; rank[c] += 1
    seen = [False]*n; cyc = []
    for i in range(n):
        if not seen[i]:
            j = i; cl = 0
            while not seen[j]: seen[j] = True; j = LF[j]; cl += 1
            cyc.append(cl)
    if cyc != [n]: return None
    row = 0; o = bytearray()
    for _ in range(n): o.append(L[row]); row = LF[row]
    s = bytes(o[::-1]); dd = s+s
    for r in range(n):
        if 48 <= dd[r] <= 57 and 48 <= dd[r+1] <= 57 and dd[r+2] == 124:
            t = dd[r:r+n]
            if zlib.crc32(t) & 0xffffffff == crc: return t
    return None

def try_stream(st, crc):
    L = decode_expand(st[7:])
    if L is None: return None
    return bwt_solve(L, crc)

groups = defaultdict(list)
for k in sorted(files):
    if not k.startswith('weaves/'): continue
    w = files[k]; crc = struct.unpack('>I', w[:4])[0]; prev = w[6]
    groups[(crc, prev)].append(k)

solved_by_prev = {}
for (crc, prev), ms in sorted(groups.items(), key=lambda x: x[0][1]):
    arr = [files[m] for m in ms]; n = len(arr); Ls = len(arr[0])
    base = bytearray(arr[0])
    for i in range(Ls): base[i] = Counter(a[i] for a in arr).most_common(1)[0][0]
    base = bytes(base)
    t = try_stream(base, crc)
    if t:
        solved_by_prev[prev] = (crc, t); print('MAJ', crc, prev, t); continue
    diffpos = [(i, tuple(sorted(set(a[i] for a in arr)))) for i in range(Ls) if len(set(a[i] for a in arr)) > 1]
    found = None
    if len(diffpos) <= 12:
        for combo in itertools.product(*[v for _, v in diffpos]):
            st = bytearray(base)
            for (i, _), val in zip(diffpos, combo): st[i] = val
            t = try_stream(bytes(st), crc)
            if t: found = (combo, t); break
    if found:
        solved_by_prev[prev] = (crc, found[1]); print('COMBO', crc, prev, found[1])
    else:
        print('FAIL', crc, prev, 'n', n, 'diffpos', len(diffpos))

# chain from prev 0
cur = 0; chunks = {}; order = []
for idx in range(16):
    if cur not in solved_by_prev: print('chain break at', cur); break
    crc, t = solved_by_prev[cur]
    cidx = int(t[:2]); chunks[cidx] = t[3:].decode()
    order.append(cidx); cur = crc & 0xff
print('chunks found', len(chunks), 'indices', sorted(chunks))
ans0 = ''.join(chunks[i] for i in range(16)) if len(chunks) == 16 else None
if ans0:
    print('len', len(ans0), 'sha', hashlib.sha256(ans0.encode()).hexdigest() == card['archive_sha256'])
    print('ans0:', ans0)

# ---------- record 1: Anonymous Scans ----------
cl = json.loads(cs[1][1]['clouds.json'])
G = [tuple(p) for p in cl['global']]; scans = cl['scans']; mp = cl['matching_points']
Gset = set(G)
out = []
for sc in scans:
    pts = [tuple(p) for p in sc['points']]
    sols = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            votes = Counter()
            for l in pts:
                m = (signs[0]*l[perm[0]], signs[1]*l[perm[1]], signs[2]*l[perm[2]])
                for g in G:
                    votes[(g[0]-m[0], g[1]-m[1], g[2]-m[2])] += 1
            for t, c in votes.items():
                if c >= mp:
                    cnt = 0
                    for l in pts:
                        m = (signs[0]*l[perm[0]], signs[1]*l[perm[1]], signs[2]*l[perm[2]])
                        if (m[0]+t[0], m[1]+t[1], m[2]+t[2]) in Gset: cnt += 1
                    if cnt == mp: sols.append((perm, signs, t))
    sols = list(dict.fromkeys(sols))
    print(sc['id'], 'sols', len(sols), sols[:2])
    assert len(sols) == 1
    perm, signs, t = sols[0]
    out.append((sc['id'], list(perm)+list(signs)+list(t)))
out.sort(key=lambda x: x[0])
ans1 = ';'.join(f"{sid}:" + ','.join(map(str, v)) for sid, v in out)
print('ans1:', ans1)

if ans0:
    state['44'] = [ans0, ans1]
    json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
    try:
        c2 = lib.parse(lib.decrypt(byseq, 45, '\n'.join(state['44']).encode(), b'PI'))
        print('SEQ45 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
    except Exception as e:
        print('seq45 FAIL', repr(e))
