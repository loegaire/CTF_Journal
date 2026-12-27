import json, numpy as np
from PIL import Image

IMG = "/home/thinh/ctf/bypassctf/artifacts/jackson.png"
SUR = json.load(open("/home/thinh/ctf/bypassctf/scratch/jackson_survey.json"))["survey"]
MOD = SUR["modulus"]
palette = np.array(SUR["palette"], dtype=int)
anchor_colors = np.array(SUR["anchor_colors"], dtype=int)
im = np.array(Image.open(IMG).convert("RGB")).astype(int)
H, W, _ = im.shape
print("img", im.shape)
N = len(SUR["panels"])
pw = W // N
print("panel width", pw)

def find_anchor_pixels(panel, color, tol=6):
    d = np.abs(panel - color).sum(axis=2)
    ys, xs = np.where(d <= tol)
    return list(zip(xs.tolist(), ys.tolist()))

def solve_mod(A, b, m):
    """solve A x = b mod prime m; A: k x n, b: k"""
    A = A.copy() % m
    b = b.copy() % m
    k, n = A.shape
    M = np.concatenate([A, b.reshape(-1, 1)], axis=1).astype(int)
    row = 0
    piv = []
    for col in range(n):
        pr = None
        for r in range(row, k):
            if M[r, col] % m != 0:
                pr = r; break
        if pr is None:
            continue
        M[[row, pr]] = M[[pr, row]]
        inv = pow(int(M[row, col]), -1, m)
        M[row] = (M[row] * inv) % m
        for r in range(k):
            if r != row and M[r, col] % m != 0:
                M[r] = (M[r] - M[r, col] * M[row]) % m
        piv.append(col)
        row += 1
        if row == k:
            break
    # consistency
    for r in range(row, k):
        if all(M[r, c] % m == 0 for c in range(n)) and M[r, n] % m != 0:
            return None
    if len(piv) < n:
        return None  # underdetermined
    x = [0] * n
    for r, c in enumerate(piv):
        x[c] = M[r, n] % m
    return x

results = []
for p in range(N):
    panel = im[:, p * pw:(p + 1) * pw]
    anchors_log = SUR["panels"][p]["anchors"]
    print("=" * 8, "panel", p, "shape", panel.shape)
    pairs = []
    for k, col in enumerate(anchor_colors):
        pix = find_anchor_pixels(panel, col)
        print(" anchor", k, "color", col.tolist(), "-> physical pixels:", pix[:4], "count", len(pix))
        if len(pix) == 1:
            pairs.append((anchors_log[k], pix[0]))
    # build linear system for X and Y
    A = []
    bx = []
    by = []
    for (lx, ly), (px, py) in pairs:
        A.append([lx, ly, 1])
        bx.append(px)
        by.append(py)
    A = np.array(A)
    solx = solve_mod(A, np.array(bx), MOD)
    soly = solve_mod(A, np.array(by), MOD)
    print(" solx", solx, "soly", soly)
    if solx is None or soly is None:
        print("FAILED to solve")
        continue
    a, b_, tx = solx
    c, d, ty = soly
    # verify all pairs
    ok = True
    for (lx, ly), (px, py) in pairs:
        X = (a * lx + b_ * ly + tx) % MOD
        Y = (c * lx + d * ly + ty) % MOD
        if (X, Y) != (px, py):
            ok = False
            print(" MISM match", (lx, ly), (X, Y), (px, py))
    print(" affine verified:", ok, f"X=({a}x+{b_}y+{tx}) Y=({c}x+{d}y+{ty}) mod {MOD}")
    # invert: physical from logical
    loggrid = np.full((MOD, MOD), -1, int)
    anchor_mask = np.zeros((MOD, MOD), bool)
    for x in range(MOD):
        for y in range(MOD):
            X = (a * x + b_ * y + tx) % MOD
            Y = (c * x + d * y + ty) % MOD
            col = panel[Y, X]
            dd = np.abs(palette - col).sum(axis=1)
            da = np.abs(anchor_colors - col).sum(axis=1)
            if da.min() <= 6:
                anchor_mask[x, y] = True
                loggrid[x, y] = -1
            else:
                loggrid[x, y] = int(dd.argmin())
    results.append((loggrid, anchor_mask))
    # print grid preview
    for y in range(MOD):
        print("".join("A" if anchor_mask[x, y] else str(loggrid[x, y]) for x in range(MOD)))
np.save("/home/thinh/ctf/bypassctf/scratch/jackson_grids.npy", np.array([r[0] for r in results]))
np.save("/home/thinh/ctf/bypassctf/scratch/jackson_anchors.npy", np.array([r[1] for r in results]))
