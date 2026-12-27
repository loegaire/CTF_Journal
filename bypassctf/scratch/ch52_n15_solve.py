import json

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note15.json'))
g = n["evidence"][0]["json"]
items = g["items"]; B = g["budgets"]
N = len(items); H = N // 2
V = [it["value"] for it in items]
C = [it["costs"] for it in items]

def enum(lo, hi):
    m = hi - lo
    out = []
    for mask in range(1 << m):
        c0 = c1 = c2 = v = 0
        for i in range(m):
            if mask >> i & 1:
                idx = lo + i
                c0 += C[idx][0]; c1 += C[idx][1]; c2 += C[idx][2]; v += V[idx]
        if c0 <= B[0] and c1 <= B[1] and c2 <= B[2]:
            out.append((mask, c0, c1, c2, v))
    return out

A = enum(0, H)
Bs = enum(H, N)
print("sizes", len(A), len(Bs))

byval = {}
for a in A:
    byval.setdefault(a[4], []).append(a)
aval = sorted(byval.keys(), reverse=True)

bestv = -1
for (bm, b0, b1, b2, bv) in Bs:
    for av in aval:
        if av + bv <= bestv:
            break
        for a in byval[av]:
            if a[1] + b0 <= B[0] and a[2] + b1 <= B[1] and a[3] + b2 <= B[2]:
                bestv = max(bestv, av + bv)
                break
        else:
            continue
        break
print("best value:", bestv)

best = None
for (bm, b0, b1, b2, bv) in Bs:
    av = bestv - bv
    if av not in byval:
        continue
    for a in byval[av]:
        if a[1] + b0 <= B[0] and a[2] + b1 <= B[1] and a[3] + b2 <= B[2]:
            ids = [items[i]["id"] for i in range(H) if a[0] >> i & 1] + [items[H + i]["id"] for i in range(N - H) if bm >> i & 1]
            ids.sort()
            if best is None or ids < best:
                best = ids
print("best ids:", best)
tot = sum(V[i] for i in range(N) if items[i]["id"] in best)
print("value check:", tot, "costs check:", [sum(C[i][d] for i in range(N) if items[i]["id"] in best) for d in range(3)])
ans = f"{bestv}|" + ",".join(best)
open('/home/thinh/ctf/bypassctf/scratch/ch52_n15_answer.txt', 'w').write(ans)
print("ANSWER:", ans)
