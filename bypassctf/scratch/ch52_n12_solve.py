import json, itertools, sys

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note12.json'))
g = n["evidence"][0]["json"]
N = g["vertices"]; LS = g["left_size"]
edges = g["edges"]
quota = [(sum(1 << v for v in q["vertices"]), q["left_count"]) for q in g["quotas"]]
print("n", N, "left", LS, "edges", len(edges), "quotas", len(quota))
rest = list(range(1, N))
best = [10 ** 18, None]

# precompute weights adjacency
from collections import defaultdict
adjw = defaultdict(list)
for u, v, w in edges:
    adjw[u].append((v, w))

cnt = 0
for comb in itertools.combinations(rest, LS - 1):
    mask = 1
    for v in comb:
        mask |= 1 << v
    ok = True
    for qm, qc in quota:
        if (mask & qm).bit_count() != qc:
            ok = False
            break
    if not ok:
        continue
    # cut weight
    c = 0
    for u, v, w in edges:
        if ((mask >> u) ^ (mask >> v)) & 1:
            c += w
    if c < best[0]:
        best[0] = c
        best[1] = (0,) + comb
        print("best", c, best[1], file=sys.stderr, flush=True)
    elif c == best[0] and (0,) + comb < best[1]:
        best[1] = (0,) + comb
    cnt += 1
print("feasible combos:", cnt)
print("BEST:", best[0], best[1])
ans = f"{best[0]}|" + ",".join(map(str, best[1]))
open('/home/thinh/ctf/bypassctf/scratch/ch52_n12_answer.txt', 'w').write(ans)
print("ANSWER:", ans)
