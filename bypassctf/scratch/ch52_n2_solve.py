import json, numpy as np

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note2.json'))
g = n["evidence"][0]["json"]
imp = np.array(g["impulses"], dtype=np.int64)
print("impulses len", len(imp), "final_position", g["final_position"])
print("readings:", len(g["readings"]), "corrupt_count", g["corrupt_count"])
print("bounds:", g["initial_x_bounds"], g["initial_v_bounds"], g["divisors"], g["clock_shifts"], g["gain_options"], g["bias_bounds"], g["final_velocity_bounds"])

x0s = np.arange(g["initial_x_bounds"][0], g["initial_x_bounds"][1] + 1)
v0s = np.arange(g["initial_v_bounds"][0], g["initial_v_bounds"][1] + 1)
dlo, dhi = g["divisors"]
FP = g["final_position"]
T = len(imp)
# grid arrays
X, V = np.meshgrid(x0s, v0s, indexing="ij")
Xc = X.copy(); Vc = V.copy()
cands = []
for d in range(dlo, dhi + 1):
    X = Xc.copy(); V = Vc.copy()
    for t in range(T):
        V = V + imp[t] - np.floor_divide(X, d)
        X = X + V
    mask = (X == FP)
    ii, jj = np.where(mask)
    for a, b in zip(ii, jj):
        cands.append((int(x0s[a]), int(v0s[b]), d))
print("candidates (x0,v0,d):", len(cands))
print(cands[:20])

# now test readings
readings = g["readings"]
ks = list(range(g["clock_shifts"][0], g["clock_shifts"][1] + 1))
gains = g["gain_options"]
blo, bhi = g["bias_bounds"]
sols = []
for (x0, v0, d) in cands:
    # simulate saving trajectory
    xs = np.empty(T, dtype=np.int64)
    x = x0; v = v0
    for t in range(T):
        v = v + int(imp[t]) - (x // d)
        x = x + v
        xs[t] = x
    for k in ks:
        phys = []
        ok = True
        for r in readings:
            pt = r["tick"] + k
            if pt < 0 or pt >= T:
                ok = False; break
            phys.append(xs[pt])
        if not ok:
            continue
        phys = np.array(phys)
        sen = np.array([r["sensor"] for r in readings])
        for gain in gains:
            bl = sen - gain * phys
            # mode of bias within bounds
            vals, cnts = np.unique(bl, return_counts=True)
            for bval, cval in zip(vals, cnts):
                if cval >= len(readings) - g["corrupt_count"] and blo <= bval <= bhi:
                    sols.append((x0, v0, d, int(xs[-1]), k, gain, int(bval), int(cval), int(v)))
print("solutions:", len(sols))
for s in sols[:20]:
    print(s)
json.dump(sols, open('/home/thinh/ctf/bypassctf/scratch/ch52_n2_sols.json', 'w'))
