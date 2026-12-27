import sys, json, zlib
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 34, '\n'.join(state['33']).encode(), b'PI'))
ins = json.loads(cs[0][1]['inscriptions.json'])
alpha = ins['alphabet']; L = ins['original_length']

def lev(a, b):
    n, m = len(a), len(b)
    prev = list(range(m+1))
    for i in range(1, n+1):
        cur = [i] + [0]*m
        for j in range(1, m+1):
            cur[j] = min(prev[j]+1, cur[j-1]+1, prev[j-1] + (a[i-1] != b[j-1]))
        prev = cur
    return prev[m]

def reconstruct(rec):
    copies = rec['copies']; crc = rec['crc32']
    # use a length-24 copy as base
    base = next(c for c in copies if len(c) == 24)
    cands = set()
    for i in range(24):
        d = base[:i] + base[i+1:]  # delete inserted char -> candidate original possibly with sub
        for j in range(L):
            for ch in alpha:
                if ch == d[j]: continue
                cand = d[:j] + ch + d[j+1:]
                cands.add(cand)
    sols = []
    for cand in cands:
        if zlib.crc32(cand.encode()) & 0xffffffff != crc: continue
        if all(lev(cand, c) <= 2 for c in copies):
            sols.append(cand)
    return sols

out = {}
for rec in ins['records']:
    sols = reconstruct(rec)
    print('idx', rec['index'], 'solutions', len(sols), sols[:3])
    assert len(sols) == 1
    out[rec['index']] = sols[0]
ans0 = ''.join(out[i] for i in range(len(out)))
print('ans0 len', len(ans0), ':', ans0)
# save partial
json.dump({'ins': out, 'ans0': ans0}, open('/home/thinh/ctf/bypassctf/scratch/16/tools/ins34.json', 'w'))
