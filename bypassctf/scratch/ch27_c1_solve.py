import json, hashlib

j = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_n1.json'))
obs = j["cases"][0]["observations"][0]["json"]
p = obs["p"]
probes = obs["probes"]; target = obs["target"]; want = obs["answer_sha256"]

def inv(a):
    return pow(a, p - 2, p)

# unknown vector u = [a, b, S]
# simulate symbolically: track linear coefficients of (a,b,S) for S and compute y
def sim_coeff(xs):
    # returns list of coefficient lists for y_i in terms of (a,b,S) and constant
    # S_i = c_a*a + c_b*b + c_s*S + c_0
    ca, cb, cs, c0 = 0, 0, 1, 0   # S at start = unknown S
    ys = []
    for x in xs:
        # y = a*x + b + S_prev
        yc = (ca + x) % p, (cb + 1) % p, cs, c0
        ys.append(yc)
        # update S = 3*S + 5x + y
        ca, cb, cs, c0 = (3 * ca + yc[0]) % p, (3 * cb + yc[1]) % p, (3 * cs + yc[2]) % p, (3 * c0 + 5 * x + yc[3]) % p
    return ys

# build linear system from probe 0 first 3 equations
xs0, ys0 = probes[0]
coeffs = sim_coeff(xs0)
rows = []
rhs = []
for i in range(3):
    ca, cb, cs, c0 = coeffs[i]
    rows.append([ca, cb, cs])
    rhs.append((ys0[i] - c0) % p)

# solve mod p
m = [rows[i][:] + [rhs[i]] for i in range(3)]
for col in range(3):
    piv = next(r for r in range(col, 3) if m[r][col] % p != 0)
    m[col], m[piv] = m[piv], m[col]
    iv = inv(m[col][col])
    m[col] = [(v * iv) % p for v in m[col]]
    for r in range(3):
        if r != col and m[r][col] % p != 0:
            f = m[r][col]
            m[r] = [(m[r][c] - f * m[col][c]) % p for c in range(4)]
a, b, S = m[0][3], m[1][3], m[2][3]
print("a,b,S =", a, b, S)

# verify all probes
ok = True
for xs, ys in probes:
    Sst = S
    for x, y in zip(xs, ys):
        if (a * x + b + Sst) % p != y % p:
            ok = False; break
        Sst = (3 * Sst + 5 * x + y) % p
    if not ok:
        break
print("probes verify:", ok)
if ok:
    ia = inv(a)
    Sst = S
    xs = []
    for y in target:
        x = ((y - b - Sst) % p) * ia % p
        xs.append(x)
        Sst = (3 * Sst + 5 * x + y) % p
    print("target x:", xs)
    msg = bytes(x for x in xs if 0 <= x < 256)
    try:
        print("msg:", msg)
    except Exception:
        pass
    print("sha ok:", hashlib.sha256(msg).hexdigest() == want)
    print("sha got:", hashlib.sha256(msg).hexdigest()[:16], "want:", want[:16])
    open('/home/thinh/ctf/bypassctf/scratch/ch27_c1_answer.txt', 'w').write(msg.decode('latin1'))
