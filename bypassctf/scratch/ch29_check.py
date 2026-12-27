import json, numpy as np

SUR = json.load(open("/home/thinh/ctf/bypassctf/scratch/jackson_survey.json"))["survey"]
MOD = SUR["modulus"]
grids = np.load("/home/thinh/ctf/bypassctf/scratch/jackson_grids.npy")
anchors = np.load("/home/thinh/ctf/bypassctf/scratch/jackson_anchors.npy")

def dihedral(a):
    out = []
    for k in range(4):
        r = np.rot90(a, k)
        out.append(r.copy())
        out.append(np.fliplr(r).copy())
    return out

mm_hist = []
allc = []
for p in range(len(SUR["panels"])):
    g = grids[p]
    a = anchors[p]
    for si, sight in enumerate(SUR["panels"][p]["sightings"]):
        S = np.array(sight, dtype=int)
        found = []
        for oi, pat in enumerate(dihedral(S)):
            for y0 in range(MOD - 4):
                for x0 in range(MOD - 4):
                    if a[x0:x0 + 5, y0:y0 + 5].any():
                        continue
                    sub = g[x0:x0 + 5, y0:y0 + 5]
                    mm = int((sub != pat).sum())
                    if mm <= 2:
                        found.append((x0 + 2, y0 + 2, oi, mm))
        best = sorted(found, key=lambda t: t[3])
        mm_hist.append(best[0][3] if best else -1)
        allc.append((p, si, best))
        if best:
            print(p, si, "->", best[:3])
        else:
            print(p, si, "NO MATCH")
print("mm hist:", {k: mm_hist.count(k) for k in set(mm_hist)})
