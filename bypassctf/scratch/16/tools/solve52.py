import sys, json
from collections import Counter, defaultdict
from itertools import combinations
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 52, '\n'.join(state['51']).encode(), b'PI'))

# ---------- record 0: Sable Grammar ----------
pc = json.loads(cs[0][1]['parallel-corpus.json']); ex = pc['examples']; queries = pc['queries']
def roles(e):
    t = e['gloss'][5]; ws = e['utterance'].split()
    if t == 'present': return ws[0], ws[1], ws[2]
    if t == 'past': return ws[2], ws[0], ws[1]
    if t == 'future': return ws[1], ws[2], ws[0]
subj = defaultdict(Counter); obj = defaultdict(Counter); verb = defaultdict(Counter)
for e in ex:
    S, O, V = roles(e)
    if e['gloss'][0] != '?': subj[S[2:-2]][e['gloss'][0]] += 1
    if e['gloss'][3] != '?': obj[O[2:-2]][e['gloss'][3]] += 1
    if e['gloss'][2] != '?': verb[V[:-2]][e['gloss'][2]] += 1
print('stems: subj', len(subj), 'obj', len(obj), 'verb', len(verb))
print('conflicts', sum(1 for d in (subj,obj,verb) for k,v in d.items() if len(v)>1))
sm = {k: v.most_common(1)[0][0] for k, v in subj.items()}
om = {k: v.most_common(1)[0][0] for k, v in obj.items()}
vm = {k: v.most_common(1)[0][0] for k, v in verb.items()}
TENSE = {'um': 'present', 'ak': 'past', 'es': 'future'}
out = []
for q in queries:
    ws = q.split()
    vw = [w for w in ws if not (w.startswith('qu') or w.startswith('za'))]
    if len(vw) != 1: vw = [w for w in ws if w[-2:] in TENSE]
    v = vw[0]; t = TENSE[v[-2:]]
    sw = [w for w in ws if w.startswith('qu')][0]; ow = [w for w in ws if w.startswith('za')][0]
    sn = 'one' if sw.endswith('il') else 'many'; on = 'one' if ow.endswith('il') else 'many'
    ss = sw[2:-2]; os_ = ow[2:-2]; vs = v[:-2]
    sN = sm.get(ss) or om.get(ss); oN = om.get(os_) or sm.get(os_); vv = vm.get(vs)
    if sN is None or oN is None or vv is None:
        print('MISS', q, ss, os_, vs, ss in sm, ss in om, os_ in sm, os_ in om, vs in vm)
        out.append('?')
    else:
        out.append(f"{sN}-{sn}-{vv}-{oN}-{on}-{t}")
ans0 = '|'.join(out)
print('ans0:', ans0[:200], '...')
print('n missing', out.count('?'))

# ---------- record 1: Meridian Ash ----------
cp = json.loads(cs[1][1]['control-points.json']); sv = json.loads(cs[1][1]['surveys.json'])
scales = cp['scales']; vpf = cp['valid_per_frame']
byframe = defaultdict(list)
for t in cp['ties']: byframe[t['frame']].append(t)
# 2D signed permutation matrices: (swap?, sx, sy)
mats = []
for swap in (False, True):
    for sx in (1, -1):
        for sy in (1, -1):
            mats.append((swap, sx, sy))
def applyM(M, p, s):
    swap, sx, sy = M
    if swap: return (s*sx*p[1], s*sy*p[0])
    return (s*sx*p[0], s*sy*p[1])
T = {}
for f, ts in byframe.items():
    cands = []
    for M in mats:
        for s in scales:
            offs = Counter()
            for t in ts:
                m = applyM(M, t['local'], s)
                offs[(t['global'][0]-m[0], t['global'][1]-m[1])] += 1
            for off, c in offs.items():
                if c == vpf: cands.append((M, s, off))
    print('frame', f, 'n', len(ts), 'cands', cands)
    assert len(cands) == 1
    T[f] = cands[0]
def to_global(f, p):
    M, s, off = T[f]; m = applyM(M, p, s)
    return (m[0]+off[0], m[1]+off[1])
badc = sorted(t['id'] for t in cp['ties'] if to_global(t['frame'], t['local']) != tuple(t['global']))
print('bad control', len(badc), badc)
stations = [(st['id'], to_global(st['frame'], st['local']), st['square_range']) for st in sv['stations']]
print('nstations', len(stations), 'genuine_ranges', sv.get('genuine_ranges'), 'limit', sv.get('limit'))
# beacon search: lines from pairs
lines = []
for i, j in combinations(range(len(stations)), 2):
    _, gi, di = stations[i]; _, gj, dj = stations[j]
    a = 2*(gi[0]-gj[0]); b = 2*(gi[1]-gj[1])
    c = gi[0]**2+gi[1]**2-di-gj[0]**2-gj[1]**2+dj
    if a or b: lines.append((a, b, c))
lines = list(set(lines))
print('lines', len(lines))
lim = sv.get('limit', 2048)
def matches(B):
    return [sid for sid, g, d in stations if (g[0]-B[0])**2 + (g[1]-B[1])**2 == d]
cand = set()
for (a1, b1, c1), (a2, b2, c2) in combinations(lines, 2):
    det = a1*b2 - a2*b1
    if det == 0: continue
    xn = c1*b2 - c2*b1; yn = a1*c2 - a2*c1
    if xn % det or yn % det: continue
    x = xn//det; y = yn//det
    if -lim <= x <= lim and -lim <= y <= lim: cand.add((x, y))
res = sorted(((len(matches(B)), B, matches(B)) for B in cand), key=lambda r: -r[0])
for cnt, B, m in res[:5]: print('cand', B, 'matches', cnt)
best = res[0]
B = best[1]; genuine = best[2]
badr = sorted(sid for sid, g, d in stations if sid not in set(genuine))
ans1 = f"{B[0]},{B[1]}|{','.join(badc)}|{','.join(badr)}"
print('ans1:', ans1)

if '?' not in out:
    state['52'] = [ans0, ans1]
    json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
    try:
        c2 = lib.parse(lib.decrypt(byseq, 53, '\n'.join(state['52']).encode(), b'PI'))
        print('SEQ53 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
    except Exception as e:
        print('seq53 FAIL', repr(e))
