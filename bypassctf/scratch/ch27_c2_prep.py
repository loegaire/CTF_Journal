import json, pickle
import numpy as np

T = pickle.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_tiles.pkl', 'rb'))
j = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_n1.json'))
card = None
for o in j["cases"][1]["observations"]:
    if o.get("name") == "mural-card.json":
        card = o["json"]
THR = card["threshold"]; SIZE = card["size"]; ANCHOR = card["anchor"]
TIDS = sorted(T.keys()); N = len(TIDS)
ANCHOR_I = TIDS.index(ANCHOR)

def rot_cw(img, k):
    return img if k == 0 else np.rot90(img, -k).copy()

def edges_of(img):
    return [img[0, 1:-1], img[1:-1, -1], img[-1, 1:-1][::-1], img[1:-1, 0][::-1]]

# candidate id = ti*4 + k
E = [None] * (N * 4)
DARK = [None] * (N * 4)
for ti in range(N):
    for k in range(4):
        img = rot_cw(T[TIDS[ti]], k)
        es = edges_of(img)
        E[ti * 4 + k] = [e.astype(np.int32) for e in es]
        DARK[ti * 4 + k] = tuple(bool((e.max() <= 6)) for e in es)

def dist(a, b):
    return int(np.abs(a - b[::-1]).sum())

# compat: right of a with left of b (sides 1<->3), bottom of a with top of b (2<->0)
compR = [set() for _ in range(N * 4)]
compD = [set() for _ in range(N * 4)]
allids = list(range(N * 4))
for a in allids:
    ta = a // 4
    for b in allids:
        if b // 4 == ta: continue
        # horizontal: a right (1) vs b left (3)
        if (not DARK[a][1]) and (not DARK[b][3]) and dist(E[a][1], E[b][3]) <= THR:
            compR[a].add(b)
        if (not DARK[a][2]) and (not DARK[b][0]) and dist(E[a][2], E[b][0]) <= THR:
            compD[a].add(b)

# cells: (r,c) index 0..48; domain = candidates whose dark pattern matches
def cell_needs(r, c):
    # returns tuple: need_top_dark, need_right_dark, need_bottom_dark, need_left_dark
    return (r == 0, c == SIZE - 1, r == SIZE - 1, c == 0)

cand_type = {}
for cid in range(N * 4):
    cand_type[cid] = DARK[cid]

domains = []
for r in range(SIZE):
    for c in range(SIZE):
        need = cell_needs(r, c)
        dom = [cid for cid in allids if cand_type[cid] == need]
        domains.append(set(dom))
# anchor
domains[0] &= {ANCHOR_I * 4 + k for k in range(4)}
print("anchor domain:", domains[0])
print("domain sizes:", [len(d) for d in domains])

# quick propagation check
print("type tiles:", {need: sum(1 for cid in allids if cand_type[cid] == need) for need in set(cand_type.values())})
pickle.dump({"E": E, "DARK": DARK, "compR": compR, "compD": compD, "allids": allids, "TIDS": TIDS, "THR": THR, "SIZE": SIZE, "ANCHOR_I": ANCHOR_I}, open('/home/thinh/ctf/bypassctf/scratch/ch27_c2_prep.pkl', 'wb'))
