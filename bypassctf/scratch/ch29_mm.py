import json, numpy as np, collections

SUR = json.load(open("/home/thinh/ctf/bypassctf/scratch/jackson_survey.json"))["survey"]
MOD = SUR["modulus"]
grids = np.load("/home/thinh/ctf/bypassctf/scratch/jackson_grids.npy")
anchors = np.load("/home/thinh/ctf/bypassctf/scratch/jackson_anchors.npy")
pairs = collections.Counter()
for p in range(len(SUR["panels"])):
    g = grids[p]; a = anchors[p]
    for si, sight in enumerate(SUR["panels"][p]["sightings"]):
        S = np.array(sight, dtype=int)
        best = None
        for oi in range(8):
            r = np.rot90(S, oi % 4)
            pat = r if oi < 4 else np.fliplr(r)
            for y0 in range(MOD - 4):
                for x0 in range(MOD - 4):
                    if a[x0:x0 + 5, y0:y0 + 5].any():
                        continue
                    sub = g[x0:x0 + 5, y0:y0 + 5]
                    d = (sub != pat)
                    mm = int(d.sum())
                    if mm <= 2 and (best is None or mm < best[3]):
                        best = (x0 + 2, y0 + 2, oi, mm, sub.copy(), pat.copy())
        if best:
            sub, pat = best[4], best[5]
            for i in range(5):
                for j in range(5):
                    if sub[i, j] != pat[i, j]:
                        pairs[(int(pat[i, j]), int(sub[i, j]))] += 1
print("mismatch (pattern,grid) pairs:", pairs.most_common(15))
