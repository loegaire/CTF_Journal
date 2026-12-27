import pickle, sys, json

P = pickle.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_c2_prep.pkl', 'rb'))
E = P["E"]; DARK = P["DARK"]; compR = P["compR"]; compD = P["compD"]; allids = P["allids"]
TIDS = P["TIDS"]; SIZE = P["SIZE"]; ANCHOR_I = P["ANCHOR_I"]; THR = P["THR"]
N = len(TIDS)
NT = SIZE * SIZE

def cell_needs(r, c):
    return (r == 0, c == SIZE - 1, r == SIZE - 1, c == 0)

domains = []
for r in range(SIZE):
    for c in range(SIZE):
        need = cell_needs(r, c)
        domains.append({cid for cid in allids if DARK[cid] == need})
domains[0] &= {ANCHOR_I * 4 + k for k in range(4)}

# inverses
compL = [set() for _ in range(N * 4)]
compU = [set() for _ in range(N * 4)]
for a in allids:
    for b in compR[a]:
        compL[b].add(a)
    for b in compD[a]:
        compU[b].add(a)

# neighbor relations per cell: (dir, neighbor_cell, constraint kind)
# 'R': cid at right neighbor must be in compR[cid]; from right neighbor perspective: cid in compL[b]
rels = []
for i in range(NT):
    r, c = divmod(i, SIZE)
    nb = {}
    if c + 1 < SIZE: nb["R"] = i + 1
    if c - 1 >= 0: nb["L"] = i - 1
    if r + 1 < SIZE: nb["D"] = i + SIZE
    if r - 1 >= 0: nb["U"] = i - SIZE
    rels.append(nb)

def propagate(domains, assigned):
    """arc consistency; returns (ok, domains, assigned)"""
    doms = [set(d) for d in domains]
    ch = set(range(NT))
    while ch:
        i = ch.pop()
        di = doms[i]
        if not di:
            return False, None, None
        # restricto to one tile per cell: if a tile is in assigned -> already removed
        for d, j in rels[i].items():
            dj = doms[j]
            if not dj:
                return False, None, None
            if d == "R":
                allowed = set()
                for a in di: allowed |= compR[a]
                nd = dj & allowed
            elif d == "L":
                allowed = set()
                for a in di: allowed |= compL[a]
                nd = dj & allowed
            elif d == "D":
                allowed = set()
                for a in di: allowed |= compD[a]
                nd = dj & allowed
            else:
                allowed = set()
                for a in di: allowed |= compU[a]
                nd = dj & allowed
            if nd != dj:
                if not nd:
                    return False, None, None
                doms[j] = nd
                ch.add(j)
        # all-diff: if domain singleton, remove that tile from others
        if len(di) == 1:
            cid = next(iter(di)); tile = cid // 4
            for j in range(NT):
                if j != i:
                    dj = doms[j]
                    rem = {x for x in dj if x // 4 == tile}
                    if rem:
                        doms[j] = dj - rem
                        ch.add(j)
    return True, doms, assigned

solutions = []

def search(doms, assigned):
    if len(solutions) > 1:
        return
    # find unassigned cell w/ min domain
    best = None
    for i in range(NT):
        if i in assigned: continue
        l = len(doms[i])
        if l == 0: return
        if best is None or l < best[1]:
            best = (i, l)
            if l == 1: break
    if best is None:
        solutions.append(dict(assigned))
        return
    i, l = best
    for cid in sorted(doms[i]):
        a2 = dict(assigned); a2[i] = cid
        d2 = [set(d) for d in doms]
        d2[i] = {cid}
        # remove same tile from others
        tile = cid // 4
        for j in range(NT):
            if j != i:
                d2[j] = {x for x in d2[j] if x // 4 != tile}
        ok, d3, _ = propagate(d2, a2)
        if not ok: continue
        search(d3, a2)
        if len(solutions) > 1:
            return

ok, doms, _ = propagate(domains, {})
print("initial propagation:", ok, "domain sizes:", sorted(len(d) for d in doms)[:10])
if ok:
    search(doms, {})
print("solutions:", len(solutions))
if solutions:
    sol = solutions[0]
    out = []
    for i in range(NT):
        cid = sol[i]
        ti, k = cid // 4, cid % 4
        out.append(f"{TIDS[ti]}:{k}")
    ans = ",".join(out)
    print("ANSWER:", ans[:400])
    open('/home/thinh/ctf/bypassctf/scratch/ch27_c2_answer.txt', 'w').write(ans)
