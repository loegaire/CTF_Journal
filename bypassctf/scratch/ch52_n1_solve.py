import json, heapq, sys

g = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_n1_graph.json'))
nodes = g["nodes"]
N = len(nodes)
idx = {n: i for i, n in enumerate(nodes)}
cp0, cp1 = idx[g["checkpoints"][0]], idx[g["checkpoints"][1]]
EB, RB, DL = g["energy"], g["risk"], g["deadline"]
PC, PD, CF = g["permit_color"], g["permit_discount"], g["change_fee"]
COLORS = sorted(set(e[7] for e in g["edges"]))
cbit = {c: 1 << i for i, c in enumerate(COLORS)}
fullmask = sum(cbit.values())
print("colors", COLORS, "fullmask", fullmask)

adj = {}
for e in g["edges"]:
    a, b = idx[e[1]], idx[e[2]]
    adj.setdefault(a, []).append(e)

def shift(t, period, phase, span):
    r = (t - phase) % period
    return t if r < span else t + (period - r)

# best[state] = list of [cost, time, path, voucher] pareto over (cost,time), path-lex tie-break
best = {}
pq = []
start = (0, 0, 0, 0, 0, 0, -1)
best[start] = [(0, 0, (0,), "")]
heapq.heappush(pq, (0, 0, (0,), "", start))

def try_insert(state, cost, time, path, voucher):
    lst = best.setdefault(state, [])
    cand_key = (time, path, voucher)
    # dominance check
    for c2, t2, p2, v2 in lst:
        if c2 <= cost and t2 <= time:
            if c2 == cost and t2 == time and (path, voucher) < (p2, v2):
                continue  # new is better on tie: replace
            return False
    # remove dominated by new
    lst2 = []
    for c2, t2, p2, v2 in lst:
        if cost <= c2 and time <= t2:
            if cost == c2 and time == t2 and (p2, v2) < (path, voucher):
                lst2.append((c2, t2, p2, v2))
            continue
        lst2.append((c2, t2, p2, v2))
    lst2.append((cost, time, path, voucher))
    best[state] = lst2
    heapq.heappush(pq, (cost, time, path, voucher, state))
    return True

count = 0
ans = None
while pq:
    cost, time, path, vstr, state = heapq.heappop(pq)
    u, en, rk, mask, cp, v, lc = state
    lst = best.get(state, [])
    if (cost, time, path, vstr) not in lst:
        continue
    count += 1
    if count % 500000 == 0:
        print("pop", count, "states", len(best), file=sys.stderr, flush=True)
    if u == N - 1 and cp == 2 and v == 1 and mask == fullmask:
        ns = ">".join(nodes[i] for i in path)
        ans = f"{ns}|{vstr}|{cost}|{time}"
        print("ANSWER:", ans)
        break
    for e in adj.get(u, []):
        eid, a, b, toll, dur, ene, risk, col, per, pha, span = e
        b = idx[b]
        ne = en + ene
        nr = rk + risk
        if ne > EB or nr > RB:
            continue
        dep = shift(time, per, pha, span)
        arr = dep + dur
        if arr > DL:
            continue
        nmask = mask | cbit[col]
        ncp = cp
        if cp == 0 and b == cp0:
            ncp = 1
        elif cp == 1 and b == cp1:
            ncp = 2
        fee = CF if (lc != -1 and lc != col) else 0
        # no voucher
        try_insert((b, ne, nr, nmask, ncp, v, col), cost + toll + fee, arr, path + (b,), vstr)
        # use voucher
        if v == 0 and cp >= 1 and col == PC:
            try_insert((b, ne, nr, nmask, ncp, 1, col), cost + max(0, toll - PD) + fee, arr, path + (b,), eid)

print("pops", count, "final states", len(best))
if ans:
    open('/home/thinh/ctf/bypassctf/scratch/ch52_n1_answer.txt', 'w').write(ans)
