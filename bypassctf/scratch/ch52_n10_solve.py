import json, sys

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note10.json'))
g = n["evidence"][0]["json"]
P = g["placement"]; I = g["interaction"]; D = g["distance"]
M = len(P)
INF = 10 ** 18
allowed = [[j for j in range(M) if P[i][j] is not None] for i in range(M)]
print("allowed per instrument:", [len(a) for a in allowed])
# greedy upper bound
best = [INF, None]
order = sorted(range(M), key=lambda i: len(allowed[i]))
print("order", order)

# DFS over instruments in a fixed order (0..M-1 simpler for cost accounting); use index order
def dfs(i, used, assign, cur):
    global nodes
    nodes += 1
    if cur >= best[0]:
        return
    if i == M:
        if cur < best[0]:
            best[0] = cur; best[1] = list(assign)
            print("new best", cur, assign, file=sys.stderr, flush=True)
        return
    # lower bound: min (placement + interaction with assigned) among free sites
    lb = cur
    for k in range(i, M):
        mn = INF
        for s in allowed[k]:
            if not (used >> s) & 1:
                v = P[k][s]
                for p in range(i):
                    v += I[k][p] * D[s][assign[p]]
                if v < mn:
                    mn = v
        if mn == INF:
            return
        lb += mn
    if lb >= best[0]:
        return
    for s in allowed[i]:
        if (used >> s) & 1:
            continue
        add = P[i][s]
        for p in range(i):
            add += I[i][p] * D[s][assign[p]]
        assign.append(s)
        dfs(i + 1, used | (1 << s), assign, cur + add)
        assign.pop()

# get initial best via greedy random / local search to improve pruning
import random
random.seed(1)
def cost(perm):
    c = 0
    for i in range(M):
        if P[i][perm[i]] is None:
            return INF
        c += P[i][perm[i]]
    for i in range(M):
        for k in range(i):
            c += I[i][k] * D[perm[i]][perm[k]]
    return c

# quick local search from random feasible
bestperm = None
for trial in range(50):
    perm = [-1] * M
    used = 0
    ok = True
    for i in order:
        cands = [s for s in allowed[i] if not (used >> s) & 1]
        if not cands:
            ok = False; break
        s = random.choice(cands)
        perm[i] = s; used |= 1 << s
    if not ok:
        continue
    c = cost(perm)
    if c < best[0]:
        best[0] = c; best[1] = list(perm)
print("initial best", best[0], best[1], file=sys.stderr)
nodes = 0
dfs(0, 0, [], 0)
print("dfs done", file=sys.stderr)
print("BEST", best[0], best[1])
ans = ",".join(map(str, best[1])) + "|" + str(best[0])
open('/home/thinh/ctf/bypassctf/scratch/ch52_n10_answer.txt', 'w').write(ans)
print("ANSWER:", ans)
