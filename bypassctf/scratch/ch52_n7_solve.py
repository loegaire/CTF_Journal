import json, collections

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note7.json'))
g = n["evidence"][0]["json"]
N = g["nodes"]
edges = g["edges"]
need = g["demand"]
print("N", N, "edges", len(edges), "demand", need, "sample", edges[0])

G = [[] for _ in range(N)]
pos = {}
rev = {}
for i, (eid, fr, to, cap, cost) in enumerate(edges):
    p = len(G[fr]); G[fr].append([to, cap, cost, i])
    q = len(G[to]); G[to].append([fr, 0, -cost, i])
    pos[i] = (fr, p)
    rev[(fr, p)] = (to, q)
    rev[(to, q)] = (fr, p)

flow = 0; cost_total = 0
while flow < need:
    dist = [10 ** 18] * N; inq = [False] * N; pre = [None] * N
    dist[0] = 0
    dq = collections.deque([0]); inq[0] = True
    while dq:
        u = dq.popleft(); inq[u] = False
        for k, e in enumerate(G[u]):
            if e[1] > 0 and dist[u] + e[2] < dist[e[0]]:
                dist[e[0]] = dist[u] + e[2]; pre[e[0]] = (u, k)
                if not inq[e[0]]:
                    dq.append(e[0]); inq[e[0]] = True
    if pre[N - 1] is None:
        print("NO PATH at flow", flow); break
    add = need - flow; v = N - 1
    while v != 0:
        u, k = pre[v]; add = min(add, G[u][k][1]); v = u
    v = N - 1
    while v != 0:
        u, k = pre[v]; e = G[u][k]; e[1] -= add
        ru, rk = rev[(u, k)]; G[ru][rk][1] += add; v = u
    flow += add; cost_total += add * dist[N - 1]

print("flow", flow, "cost", cost_total)
out = []
for i, (eid, fr, to, cap, cost) in enumerate(edges):
    fr_, p = pos[i]
    used = cap - G[fr_][p][1]
    if used > 0:
        out.append(f"{eid}:{used}")
out.sort()
ans = f"{cost_total}|" + ",".join(out)
print("ANSWER:", ans[:400])
open('/home/thinh/ctf/bypassctf/scratch/ch52_n7_answer.txt', 'w').write(ans)
print("len", len(ans))
