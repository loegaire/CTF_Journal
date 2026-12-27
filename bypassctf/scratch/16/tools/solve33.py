import sys, json, hashlib, itertools
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 33, '\n'.join(state['32']).encode(), b'PI'))

# ---------- record 0: Residue Chronicle ----------
cap = json.loads(cs[0][1]['captures.json'])
cal = json.loads(cs[0][1]['channel-calibration.json'])
chans = cal['channels']
faults = cap['faults']; bit_limit = cap['bit_limit']
calmap = {}
for ch in chans:
    p = ch['modulus']; vec = ch['test_vectors']; m = len(vec)
    best = None
    for i, j in itertools.combinations(range(m), 2):
        x1, y1 = vec[i][0] % p, vec[i][1] % p
        x2, y2 = vec[j][0] % p, vec[j][1] % p
        if x1 == x2: continue
        g = (y2 - y1) * pow(x2 - x1, -1, p) % p
        if g == 0: continue
        b = (y1 - g * x1) % p
        inl = [k for k in range(m) if (g * (vec[k][0] % p) + b) % p == vec[k][1] % p]
        if best is None or len(inl) > best[0]: best = (len(inl), g, b)
    assert best[0] == m - cal['faults_per_channel'], (ch['channel'], best)
    calmap[ch['channel']] = (p, best[1], best[2])
    print(ch['channel'], 'p', p, 'gain', best[1], 'bias', best[2], 'inliers', best[0], '/', m)

# residues from captures
res = []
for r in cap['records']:
    c = r['channel']; p, g, b = calmap[c]
    v = (r['captured'] - b) * pow(g, -1, p) % p
    res.append((c, p, v))
allp = 1
for _, p, _ in res: allp *= p
print('product of all moduli bits', allp.bit_length(), '2^150', 2**150)
# find subset of 24-5 channels whose CRT < 2^150
bestN = None; badset = None
cnt = 0
for drop in itertools.combinations(range(len(res)), faults):
    keep = [res[i] for i in range(len(res)) if i not in drop]
    # CRT
    M = 1
    for _, p, _ in keep: M *= p
    N = 0
    for _, p, v in keep:
        Mi = M // p
        N = (N + v * Mi * pow(Mi, -1, p)) % M
    if N < (1 << bit_limit):
        cnt += 1
        if bestN is None: bestN = N; badset = [res[i][0] for i in drop]
print('subsets with CRT<2^150:', cnt, 'badset', badset)
print('N bits', bestN.bit_length())
nb = bestN.to_bytes(19, 'big')
print('sha', hashlib.sha256(nb).hexdigest(), 'target', cap['sha256'], hashlib.sha256(nb).hexdigest() == cap['sha256'])
ans0 = f"{bestN}|{','.join(sorted(badset))}"
print('ans0:', ans0)

# ---------- record 1: Drift Register ----------
cr = json.loads(cs[1][1]['clock-register.json'])
calib = cr['calibration']; events = cr['events']
gains = cr['gain_options']; bl, bh = cr['bias_bounds']; pl, ph = cr['step_period_bounds']
bad_per = cr['bad_per_device']
from collections import defaultdict
bydev = defaultdict(list)
for c in calib: bydev[c['device']].append((c['reference'], c['raw']))
devs = sorted(bydev)
print('devices', devs, {d: len(v) for d, v in bydev.items()})
params = {}
for d in devs:
    pts = bydev[d]; best = None
    for g in gains:
        for P in range(pl, ph + 1):
            # for each pt: b = raw - g*t - floor(t/P); count most common b
            from collections import Counter
            cntb = Counter()
            for t, raw in pts:
                b = raw - g * t - t // P
                cntb[b] += 1
            for b, c in cntb.items():
                if bl <= b <= bh and (best is None or c > best[0]):
                    best = (c, g, b, P)
    print(d, 'best inliers', best[0], 'of', len(pts), 'g,b,P', best[1:])
    assert best[0] == len(pts) - bad_per
    params[d] = best[1:]
# recover event times
ev = []
for e in events:
    d = e['device']; raw = e['raw']; g, b, P = params[d]
    sols = []
    for r in range(P):
        num = raw - b - g * r
        den = g * P + 1
        if num % den == 0:
            q = num // den
            if q >= 0:
                t = P * q + r
                if g * t + b + t // P == raw: sols.append(t)
    assert len(sols) == 1, (e, sols)
    ev.append((sols[0], e['id'], d))
ev.sort()
print('times distinct:', len(set(t for t, _, _ in ev)) == len(ev))
ids = ','.join(i for _, i, _ in ev)
cals = ';'.join(f"{d}:{params[d][0]},{params[d][1]},{params[d][2]}" for d in devs)
ans1 = f"{ids}|{cals}"
print('ans1:', ans1)

state['33'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 34, '\n'.join(state['33']).encode(), b'PI'))
    print('SEQ34 DECRYPT OK', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq34 FAIL', repr(e))
