import json

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note14.json'))
g = n["evidence"][0]["json"]
SYM = g["symbols"]; TERMS = g["terminals"]; LC = g["leaf_costs"]; RULES = g["rules"]; ROOT = g["root"]
nT = len(TERMS)
print("len", nT, "syms", SYM, "root", ROOT)

# rules grouped by (L,R)
by_lr = {}
for P, L, R, c in RULES:
    by_lr.setdefault((L, R), []).append((P, c))

INF = 10 ** 18
# dp[i][j][sym] = (cost, string)
dp = [[{} for _ in range(nT + 1)] for _ in range(nT + 1)]
for i, t in enumerate(TERMS):
    for s in SYM:
        dp[i][i + 1][s] = (LC[s][t], f"{s}({t})")
for length in range(2, nT + 1):
    for i in range(0, nT - length + 1):
        j = i + length
        cell = {}
        for k in range(i + 1, j):
            A = dp[i][k]; B = dp[k][j]
            if not A or not B:
                continue
            for (L, R), prs in by_lr.items():
                la = A.get(L); rb = B.get(R)
                if la is None or rb is None:
                    continue
                base = la[0] + rb[0]
                for P, rc in prs:
                    c = base + rc
                    s = f"{P}({la[1]},{rb[1]})"
                    cur = cell.get(P)
                    if cur is None or c < cur[0] or (c == cur[0] and s < cur[1]):
                        cell[P] = (c, s)
        dp[i][j] = cell
res = dp[0][nT].get(ROOT)
print("cost", res[0], "len", len(res[1]))
ans = f"{res[0]}|{res[1]}"
open('/home/thinh/ctf/bypassctf/scratch/ch52_n14_answer.txt', 'w').write(ans)
print("ANSWER head:", ans[:200])
