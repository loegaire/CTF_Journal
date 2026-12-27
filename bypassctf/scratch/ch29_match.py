import json, numpy as np, hashlib

SUR = json.load(open("/home/thinh/ctf/bypassctf/scratch/jackson_survey.json"))["survey"]
MOD = SUR["modulus"]
grids = np.load("/home/thinh/ctf/bypassctf/scratch/jackson_grids.npy")
anchors = np.load("/home/thinh/ctf/bypassctf/scratch/jackson_anchors.npy")

def dihedral(a):
    """8 orientations of 5x5 array"""
    out = []
    for k in range(4):
        r = np.rot90(a, k)
        out.append(r)
        out.append(np.fliplr(r))
    return out

def slide_count(grid, anchor, pat):
    cnt = 0
    for y0 in range(MOD - 4):
        for x0 in range(MOD - 4):
            sub = grid[x0:x0 + 5, y0:y0 + 5]
            suba = anchor[x0:x0 + 5, y0:y0 + 5]
            if suba.any():
                continue  # sighting must be away from anchors
            mm = int((sub != pat).sum())
            if mm <= 2:
                cnt += 1
    return cnt

answers = []
for p in range(len(SUR["panels"])):
    g = grids[p]
    a = anchors[p]
    print("=" * 8, "panel", p)
    for si, sight in enumerate(SUR["panels"][p]["sightings"]):
        S = np.array(sight, dtype=int)
        cands = {}
        for oi, pat in enumerate(dihedral(S)):
            for y0 in range(MOD - 4):
                for x0 in range(MOD - 4):
                    if a[x0:x0 + 5, y0:y0 + 5].any():
                        continue
                    sub = g[x0:x0 + 5, y0:y0 + 5]
                    mm = int((sub != pat).sum())
                    if mm <= 2:
                        key = (x0 + 2, y0 + 2)
                        cands.setdefault(key, set()).add((oi, mm))
        # 'identify center x,y in logical coordinates' - center = (x0+2, y0+2); coordinate_order x,y
        lst = sorted(cands.keys())
        print(f" sighting {si}: {len(lst)} candidates -> {lst[:6]}")
        answers.append((p, si, lst, cands))
json.dump([{"panel": p, "sighting": si, "cands": l} for p, si, l, _ in answers],
          open("/home/thinh/ctf/bypassctf/scratch/jackson_cands.json", "w"))
print("total sightings:", len(answers), "unique:", sum(1 for _, _, l, _ in answers if len(l) == 1))
