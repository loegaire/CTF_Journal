import sys, json, random, hashlib
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 53, '\n'.join(state['52']).encode(), b'PI'))

# ---------- record 0: Numbered Shares ----------
ob = json.loads(cs[0][1]['observations.json'])
p = ob['p']; shares = ob['shares']
print('p', p, 'nshares', len(shares))
# recover x
pts = []
for a, b, c in shares:
    xs = [x for x in range(1, 101) if (x*x + 17*x + 9) % p == a % p and (x*x*x + 3*x) % p == b % p]
    if len(xs) != 1:
        print('x recovery issue', a, b, xs)
    pts.append((xs[0] if xs else None, c % p))
print('recovered xs', len(set(x for x, _ in pts)), 'sample', pts[:3])
def solve_mod(A, b, p):
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] % p: piv = r; break
        if piv is None: return None
        M[col], M[piv] = M[piv], M[col]
        inv = pow(M[col][col], -1, p)
        M[col] = [(v*inv) % p for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] % p:
                f = M[r][col]
                M[r] = [(M[r][j] - f*M[col][j]) % p for j in range(n+1)]
    return [M[i][n] % p for i in range(n)]
D = 12
random.seed(5)
best = None
for it in range(20000):
    ids = random.sample(range(len(pts)), D)
    A = [[pow(pts[i][0], k, p) for k in range(D)] for i in ids]
    b = [pts[i][1] for i in ids]
    coef = solve_mod(A, b, p)
    if coef is None: continue
    agree = sum(1 for (x, y) in pts if sum(coef[k]*pow(x, k, p) for k in range(D)) % p == y)
    if best is None or agree > best[0]:
        best = (agree, coef); print('it', it, 'agree', agree)
    if agree >= len(pts) - 9: break
print('best agree', best[0], 'of', len(pts))
coef = best[1]
ans0 = ','.join(map(str, coef))
print('ans0:', ans0)
print('sha', hashlib.sha256(ans0.encode()).hexdigest() == ob['answer_sha256'])

# ---------- record 1: Latent Channel ----------
au = json.loads(cs[1][1]['automaton.json'])
states = au['states']; tc = au['transition_cost']; ec = au['emission_cost']; start = au['start']; term = au['terminal']; obs = au['observations']
n = len(obs); S = len(states)
INF = 10**9
# f(i,s) = min cost from observation i..n-1 given state at i is s
# compute suffix DP: g[i][s] = min total cost for observations i..n-1 where state at i = s
import functools
g = [[INF]*S for _ in range(n)]
for s in range(S):
    g[n-1][s] = ec[s][obs[n-1]] + (0 if s == term else INF)
for i in range(n-2, -1, -1):
    for s in range(S):
        best = INF
        for t in range(S):
            v = ec[s][obs[i]] + tc[s][t] + g[i+1][t]
            if v < best: best = v
        g[i][s] = best
# first state: cost from start: tc[start][s] + g[0][s]
best0 = min(tc[start][s] + g[0][s] for s in range(S))
print('opt cost', best0)
# reconstruct lexicographically smallest state label sequence
path = []
s = None
rem = best0
for i in range(n):
    for cand in range(S):
        c = (tc[start][cand] if i == 0 else tc[s][cand]) + g[i][cand]
        if c == rem:
            path.append(cand); rem -= (tc[start][cand] if i == 0 else tc[s][cand]); s = cand; break
    else:
        print('reconstruct fail at', i); break
seq = ''.join(states[i] for i in path)
ans1 = f"{best0}|{seq}"
print('ans1:', ans1)
print('len', len(seq))
state['53'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 54, '\n'.join(state['53']).encode(), b'PI'))
    print('SEQ54 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq54 FAIL', repr(e))
