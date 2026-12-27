import json, sys

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note4.json'))
g = n["evidence"][0]["json"]
jobs = g["jobs"]; crews = g["crews"]; fees = g["fees"]; itrav = g["initial_travel"]
tt = g["transfer_time"]; tf = g["transfer_fee"]; TC = g["travel_charge"]
NJ = len(jobs); NC = len(crews)

def feasible_pair(c, j1, j2):
    f1 = fees[c][j1]; f2 = fees[c][j2]
    if f1 is None or f2 is None:
        return None
    s1 = max(jobs[j1]["earliest"], crews[c]["ready"] + itrav[c][j1])
    e1 = s1 + jobs[j1]["duration"]
    if e1 > jobs[j1]["latest_finish"]:
        return None
    s2 = max(jobs[j2]["earliest"], e1 + tt[j1][j2])
    e2 = s2 + jobs[j2]["duration"]
    if e2 > jobs[j2]["latest_finish"]:
        return None
    cost = f1 + f2 + tf[j1][j2] + itrav[c][j1] * TC
    iv = []
    if jobs[j1]["equipment"]:
        iv.append((s1, e1, j1))
    if jobs[j2]["equipment"]:
        iv.append((s2, e2, j2))
    return {"c": c, "j1": j1, "j2": j2, "s1": s1, "e1": e1, "s2": s2, "e2": e2, "cost": cost, "iv": iv}

opts = [[] for _ in range(NC)]
for c in range(NC):
    for j1 in range(NJ):
        for j2 in range(NJ):
            if j1 == j2:
                continue
            r = feasible_pair(c, j1, j2)
            if r:
                opts[c].append(r)
    opts[c].sort(key=lambda r: (r["j1"], r["j2"]))
    print("crew", c, "options", len(opts[c]), file=sys.stderr)

best = [None]  # (cost, vec, assign)
nodes = 0
def overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1]

def dfs(c, mask, rig, cost, assign):
    global nodes
    nodes += 1
    if best[0] is not None and cost > best[0][0]:
        return
    if c == NC:
        vec = tuple((a["j1"], a["j2"]) for a in assign)
        cand = (cost, vec, list(assign))
        if best[0] is None or (cost, vec) < (best[0][0], best[0][1]):
            best[0] = cand
            print("best:", cost, vec, file=sys.stderr, flush=True)
        return
    for o in opts[c]:
        b1 = 1 << o["j1"]; b2 = 1 << o["j2"]
        if mask & (b1 | b2):
            continue
        clash = False
        for iv in o["iv"]:
            for rv in rig:
                if overlaps(iv, rv):
                    clash = True; break
            if clash:
                break
        if clash:
            continue
        dfs(c + 1, mask | b1 | b2, rig + o["iv"], cost + o["cost"], assign + [o])

dfs(0, 0, [], 0, [])
print("nodes", nodes, file=sys.stderr)
if best[0]:
    cost, vec, assign = best[0]
    parts = []
    for a in assign:
        parts.append(f"{crews[a['c']]['id']}:{jobs[a['j1']]['id']}>{jobs[a['j2']]['id']}")
    ans = "|".join(parts) + f"|{cost}"
    print("ANSWER:", ans)
    open('/home/thinh/ctf/bypassctf/scratch/ch52_n4_answer.txt', 'w').write(ans)
