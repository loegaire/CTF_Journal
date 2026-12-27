import json, pickle, base64
import numpy as np

T = pickle.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_tiles.pkl', 'rb'))
j = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_n1.json'))
card = None
for o in j["cases"][1]["observations"]:
    if o.get("name") == "mural-card.json":
        card = o["json"]
print("card:", card)
THR = card["threshold"]; SIZE = card["size"]; ANCHOR = card["anchor"]
TIDS = sorted(T.keys())
N = len(TIDS)

def rot_cw(img, k):
    if k == 0: return img
    return np.rot90(img, -k).copy()

def edges_of(img):
    top = img[0, 1:-1]
    right = img[1:-1, -1]
    bottom = img[-1, 1:-1][::-1]
    left = img[1:-1, 0][::-1]
    return [top, right, bottom, left]

# oriented edges: E[tile_idx][ori] -> list of 4 arrays (22,3) int
E = [[None] * 4 for _ in range(N)]
DARK = [[None] * 4 for _ in range(N)]
for ti, tid in enumerate(TIDS):
    for k in range(4):
        img = rot_cw(T[tid], k)
        es = edges_of(img)
        E[ti][k] = [e.astype(np.int32) for e in es]
        DARK[ti][k] = [bool((e.max() <= 6)) for e in es]

# compatibility: for side s of (ti,k) matched against side (s+2)%4 of (tj,kj)
# dist = sum |a - b[::-1]|
# Precompute for sides pairs: horizontal: right(1) vs left(3); vertical: bottom(2) vs top(0)
def dist(a, b):
    return int(np.abs(a - b[::-1]).sum())

# For each oriented edge instance index: idx = (ti,k,s) -> count compatible partners (excluding same tile)
comp_counts = {}
for ti, tid in enumerate(TIDS):
    for k in range(4):
        for s in range(4):
            a = E[ti][k][s]
            if DARK[ti][k][s]:
                continue
            cnt = 0
            for tj in range(N):
                if tj == ti: continue
                for kj in range(4):
                    if DARK[tj][kj][(s + 2) % 4]:
                        continue
                    if dist(a, E[tj][kj][(s + 2) % 4]) <= THR:
                        cnt += 1
            comp_counts[(ti, k, s)] = cnt
import collections
vals = list(comp_counts.values())
print("compat counts stats: min", min(vals), "max", max(vals), "mean", np.mean(vals))
print("hist:", collections.Counter(vals).most_common(12))
