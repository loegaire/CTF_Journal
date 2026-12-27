import sys, json, functools
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 58, '\n'.join(state['57']).encode(), b'PI'))
it = json.loads(cs[1][1]['itinerary.json'])
costs = it['costs']; prec = it['precedence']; n = len(costs)
pred = [0]*n
for a, b in prec: pred[b] |= 1 << a
INF = 10**18
full = (1 << n) - 1
@functools.lru_cache(maxsize=None)
def mint(mask, last):
    if mask == full: return 0 if last == n-1 else INF
    best = INF
    for v in range(n):
        if mask >> v & 1: continue
        w = costs[last][v]
        if w is None: continue
        if pred[v] & ~mask: continue
        if v == n-1 and (mask | (1 << v)) != full: continue
        r = mint(mask | (1 << v), v)
        if r < INF and w + r < best: best = w + r
    return best
tot = mint(1, 0)
seq = [0]; mask = 1; last = 0; rem = tot
while mask != full:
    for v in range(n):
        if mask >> v & 1: continue
        w = costs[last][v]
        if w is None: continue
        if pred[v] & ~mask: continue
        if v == n-1 and (mask | (1 << v)) != full: continue
        if w + mint(mask | (1 << v), v) == rem:
            seq.append(v); mask |= 1 << v; last = v; rem -= w; break
ans1 = f"{tot}|{','.join(map(str, seq))}"
print('ans1:', ans1)
ans0 = 'PC2BL3XS95V2A5LP84ZZCS3WAZ3L6BMA'
state['58'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 59, '\n'.join(state['58']).encode(), b'PI'))
    print('SEQ59 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq59 FAIL', repr(e))
