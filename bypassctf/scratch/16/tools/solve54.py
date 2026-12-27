import sys, json, random, itertools
from collections import Counter, defaultdict
from fractions import Fraction
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 54, '\n'.join(state['53']).encode(), b'PI'))

# ---------- record 0: Interaction Ghost ----------
sm = json.loads(cs[0][1]['samples.json'])
F = sm['features']; B = sm['bound']; corrupt = sm['corrupt_rows']; rows = sm['rows']
print('features', F, 'bound', B, 'corrupt', corrupt, 'nrows', len(rows))

def solve_linear(A, b):
    n = len(A)
    M = [[Fraction(A[i][j]) for j in range(n)] + [Fraction(b[i])] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0: piv = r; break
        if piv is None: return None
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [M[r][j] - f*M[col][j] for j in range(n+1)]
    return [M[i][n] for i in range(n)]

def eval_model(j1, j2, coef, x):
    b = coef[0]; a = coef[1:1+F]; c = coef[1+F]
    return b + sum(a[i]*x[i] for i in range(F)) + c*x[j1]*x[j2]

random.seed(2)
best = None; solutions = []
for it in range(200000):
    j1, j2 = random.choice(list(itertools.combinations(range(F), 2)))
    ids = random.sample(range(len(rows)), F+2)
    A = []
    b = []
    for i in ids:
        x = rows[i]['features']
        A.append([1] + list(x) + [x[j1]*x[j2]])
        b.append(rows[i]['output'])
    coef = solve_linear(A, b)
    if coef is None: continue
    if any(c.denominator != 1 for c in coef): continue
    coef = [int(c) for c in coef]
    if coef[1+F] == 0: continue
    if any(abs(c) > B for c in coef): continue
    agree = sum(1 for r in rows if eval_model(j1, j2, coef, r['features']) == r['output'])
    if best is None or agree > best[0]:
        best = (agree, j1, j2, coef); print('it', it, 'agree', agree, 'pair', j1, j2, 'coef', coef)
    if agree == len(rows) - corrupt:
        solutions.append((j1, j2, coef)); break
print('best agree', best[0], 'expected', len(rows)-corrupt)
agree, j1, j2, coef = best
bad = sorted(r['id'] for r in rows if eval_model(j1, j2, coef, r['features']) != r['output'])
print('bad ids', len(bad), bad)
ans0 = f"{j1},{j2}|" + ','.join(map(str, coef)) + '|' + ','.join(bad)
print('ans0:', ans0)

# ---------- record 1: Copper Ledger ----------
bal = json.loads(cs[1][1]['balances.json']); clr = json.loads(cs[1][1]['clearing.json']); mer = json.loads(cs[1][1]['merchant.json'])
ev = {e['id']: e for e in mer['events']}; cr = {c['id']: c for c in clr['credits']}; rf = {r['id']: r for r in mer['refunds']}
print('dedup', len(ev), len(cr), len(rf))
cc = clr['clock_calibration']; rates = clr['rates']
byterm = defaultdict(list)
for r in cc: byterm[r['terminal']].append(r['raw']-r['trusted'])
off = {t: Counter(v).most_common(1)[0][0] for t, v in byterm.items()}
print('offsets', off)
def conv(n, d, amt): return (2*n*amt + d)//(2*d)
cg = defaultdict(list); pg = defaultdict(list)
for c in cr.values(): cg[(c['terminal'], c['auth'], c['rate'], c['settled_minor'])].append(c)
for e in ev.values():
    n, d = rates[e['rate']]
    pg[(e['terminal'], e['auth'], e['rate'], conv(n, d, e['minor']))].append(e)
print('groups', len(cg), len(pg), 'keys match', set(cg) == set(pg))
viol = 0; matched = {}
for k in pg:
    ps = sorted(pg[k], key=lambda e: (e['time'], e['id']))
    csort = sorted(cg[k], key=lambda c: (c['raw_time']-off[c['terminal']], c['id']))
    if len(ps) != len(csort): print('size mismatch', k)
    for e, c in zip(ps, csort):
        ct = c['raw_time']-off[c['terminal']]
        if not (ct == e['time'] or ct == e['time']+1): viol += 1
        matched[e['id']] = c['id']
print('matched', len(matched), 'time violations', viol)
pay = {pid: {'src': ev[pid]['source'], 'dst': cr[cid]['destination'], 'minor': ev[pid]['minor'],
             'settled': cr[cid]['settled_minor'], 'rate': ev[pid]['rate']} for pid, cid in matched.items()}
delta = defaultdict(int)
for p in pay.values():
    delta[p['src']] -= p['minor']; delta[p['dst']] += p['settled']
for r in rf.values():
    p = pay[r['payment']]; n, d = rates[p['rate']]; a = r['minor']
    delta[p['src']] += a; delta[p['dst']] -= conv(n, d, a)
mism = []
for ac, op in bal['opening'].items():
    comp = op + delta.get(ac, 0); rep = bal['reported_close'][ac]
    if comp != rep: mism.append((ac, rep-comp))
mism.sort()
print('mismatches', len(mism), mism)
ans1 = ','.join(f"{ac}:{d}" for ac, d in mism)
print('ans1:', ans1)

state['54'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 55, '\n'.join(state['54']).encode(), b'PI'))
    print('SEQ55 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq55 FAIL', repr(e))
