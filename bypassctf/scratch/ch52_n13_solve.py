import json

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note13.json'))
g = n["evidence"][0]["json"]
N = g["vertices"]
W = g["diagonal_cost"]
print("N", N, "matrix", len(W), len(W[0]))
print("sample W row0:", W[0][:12])

INF = 10 ** 18
# cost function: boundary edges cost 0
def w(i, j):
    if abs(i - j) == 1 or (i == 0 and j == N - 1) or (j == 0 and i == N - 1):
        return 0
    return W[i][j]

dp = [[None] * N for _ in range(N)]
for i in range(N - 1):
    dp[i][i + 1] = (0, ())
for length in range(2, N):
    for i in range(0, N - length):
        j = i + length
        bestc = INF
        bestd = None
        wd = w(i, j)
        for k in range(i + 1, j):
            c = dp[i][k][0] + dp[k][j][0] + wd
            if c > bestc:
                continue
            d = list(dp[i][k][1]) + list(dp[k][j][1])
            if wd > 0:
                d.append((i, j))
            d.sort()
            dt = tuple(d)
            if c < bestc or (c == bestc and (bestd is None or dt < bestd)):
                bestc = c
                bestd = dt
        dp[i][j] = (bestc, bestd)
c, d = dp[0][N - 1]
print("cost", c, "diags", len(d))
ans = f"{c}|" + ",".join(f"{i}-{j}" for i, j in d)
open('/home/thinh/ctf/bypassctf/scratch/ch52_n13_answer.txt', 'w').write(ans)
print("ANSWER:", ans[:300])
