import sys, json, zlib
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib
import unglossed14

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 55, '\n'.join(state['54']).encode(), b'PI'))

# ---------- record 0: Unglossed Register ----------
lex = json.loads(cs[0][1]['compound-lexicon.json'])
li = json.loads(cs[0][1]['long-inscription.json'])
sols, nodes = unglossed14.solve_lex(lex, limit=5)
print('lex solutions', len(sols), 'nodes', nodes)
w = sols[0]
syms = lex['symbols']
# decode by prefix-free scan
enc = li['encoded']
msg = []
i = 0
while i < len(enc):
    found = None
    for s in syms:
        cw = w[s]
        if enc.startswith(cw, i): found = (s, cw); break
    if found is None: print('decode fail at', i); break
    msg.append(found[0]); i += len(found[1])
msg = ''.join(msg)
print('msg len', len(msg), 'expected symbol_count', li['symbol_count'])
print('crc32', zlib.crc32(msg.encode()) & 0xffffffff, 'given', li['crc32'])
ans0 = msg + '|' + ','.join(w[s] for s in syms)
print('ans0:', ans0[:200], '...')

# ---------- record 1: Weighted Syntax ----------
pj = json.loads(cs[1][1]['parse.json'])
symbols = pj['symbols']; terminals = pj['terminals']; leaf = pj['leaf_costs']; rules = pj['rules']; root = pj['root']
n = len(terminals)
INF = 10**18
# dp[i][j] = dict nt -> (cost, string)
dp = [[None]*(n+1) for _ in range(n+1)]
for i in range(n):
    d = {}
    t = terminals[i]
    for nt in symbols:
        d[nt] = (leaf[nt][t], f"{nt}({t})")
    dp[i][i+1] = d
for length in range(2, n+1):
    for i in range(0, n-length+1):
        j = i+length
        d = {}
        for k in range(i+1, j):
            L = dp[i][k]; R = dp[k][j]
            if L is None or R is None: continue
            for (par, l, r, cost) in rules:
                if l in L and r in R:
                    c = L[l][0] + R[r][0] + cost
                    s = f"{par}({L[l][1]},{R[r][1]})"
                    cur = d.get(par)
                    if cur is None or c < cur[0] or (c == cur[0] and s < cur[1]):
                        d[par] = (c, s)
        dp[i][j] = d
best = dp[0][n][root]
print('opt cost', best[0])
ans1 = f"{best[0]}|{best[1]}"
print('ans1 len', len(ans1), ans1[:150])
state['55'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 56, '\n'.join(state['55']).encode(), b'PI'))
    print('SEQ56 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq56 FAIL', repr(e))
