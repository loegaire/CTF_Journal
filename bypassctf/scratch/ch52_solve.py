import json, itertools, hashlib, struct, hmac, zlib, base64

j = json.load(open('/home/thinh/ctf/bypassctf/artifacts/reservoir.txt'))
reg = {t["type"]: t for t in j["register"]}

# ---------- 1. Fuel route ----------
fr = reg["Fuel route"]
N = fr["nodes"]; portals = set(fr["portals"]); budget = fr["budget"]
edges = fr["edges"]
adj = [[] for _ in range(N)]
for a, b, t, f in edges:
    adj[a].append((b, t, f))
INF = 10 ** 9
# state: node, used(0/1), fuel -> min time; also track lexicographic (time,fuel,bit)
# run DP over time: Dijkstra minimizing (time) then check all (time,fuel,used) triples
import heapq
best = {}  # (node,fuel,used) -> min time
pq = [(0, 0, 0, 0)]  # time, node, fuel, used
best[(0, 0, 0)] = 0
while pq:
    tm, u, fl, used = heapq.heappop(pq)
    if best.get((u, fl, used), INF) < tm:
        continue
    for (v, t, f) in adj[u]:
        nf = fl + f
        if nf > budget:
            continue
        nt = tm + t
        if nt < best.get((v, nf, used), INF):
            best[(v, nf, used)] = nt
            heapq.heappush(pq, (nt, v, nf, used))
    if used == 0:
        for p in portals:
            if p != u:
                nf = fl
                nt = tm + 4
                key = (p, nf, 1)
                if nt < best.get(key, INF):
                    best[key] = nt
                    heapq.heappush(pq, (nt, p, nf, 1))
# collect results at node N-1
cands = []
for (u, fl, used), tm in best.items():
    if u == N - 1:
        cands.append((tm, fl, used))
cands.sort()
print("fuel route best 5:", cands[:5])
task1 = list(cands[0])

# ---------- 2. Dispatch jobs ----------
dj = reg["Dispatch jobs"]
durs, dls, profs = dj["durations"], dj["deadlines"], dj["profits"]
n = len(durs)
bestj = None  # (profit, -finish, -mask)? we compare by max profit, min finish, min mask
res2 = []
for mask in range(1 << n):
    sel = [i for i in range(n) if mask >> i & 1]
    # EDD order
    order = sorted(sel, key=lambda i: dls[i])
    t = 0; ok = True; prof = 0
    for i in order:
        t += durs[i]
        if t > dls[i]:
            ok = False; break
        prof += profs[i]
    if not ok:
        continue
    finish = t
    res2.append((prof, -finish, -mask, mask, finish, sel))
res2.sort(reverse=True)
top = res2[0]
print("dispatch best:", top[0], "finish", top[4], "mask", top[3], "sel", top[5])
print("  next few:", [(r[0], r[4], r[3]) for r in res2[:4]])
task2 = [top[0], top[4], top[3]]

# ---------- 3. Relief assignment ----------
ra = reg["Relief assignment"]
costs = ra["costs"]; groups = ra["groups"]; quota = ra["quota"]
m = len(costs)
best3 = None
for perm in itertools.permutations(range(m)):
    g0 = sum(1 for i in range(m) if groups[i] == 0 and groups[perm[i]] == 0)
    if g0 != quota:
        continue
    c = sum(costs[i][perm[i]] for i in range(m))
    key = (c, list(perm))
    if best3 is None or key < best3[0]:
        best3 = (key, perm)
print("relief best:", best3[0][0], list(best3[1]))
task3 = [best3[0][0], list(best3[1])]

results = [task1, task2, task3]
json.dump({"task1": task1, "task2": task2, "task3": task3}, open('/home/thinh/ctf/bypassctf/scratch/ch52_tasks.json', 'w'))
compact = json.dumps(results, separators=(",", ":"))
print("COMPACT:", compact)
tok = hashlib.sha256(compact.encode()).hexdigest()
print("TOKEN:", tok)

# ---------- try unsealing page 1 ----------
nb = j["notebook"]
salt = bytes.fromhex(nb["salt"])
pages = nb["pages"]

def unseal(n, prev_answer_str):
    p = pages[n - 1]
    key = hashlib.sha256(prev_answer_str.encode() + salt).digest()
    body = base64.b64decode(p["body"])
    stream = b""
    ctr = 0
    while len(stream) < len(body):
        stream += hmac.new(key, struct.pack(">H", n) + struct.pack(">I", ctr), hashlib.sha256).digest()
        ctr += 1
    pt = bytes(a ^ b for a, b in zip(body, stream))
    try:
        out = zlib.decompress(pt)
    except Exception as e:
        return None, "zlib: " + str(e)[:40]
    ok = hashlib.sha256(out).hexdigest() == p["sha256"]
    return out, f"len={len(out)} sha_ok={ok}"

out, st = unseal(1, tok)
print("page1:", st)
if out:
    print(out[:400])
