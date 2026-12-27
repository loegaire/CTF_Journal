import json, hashlib, itertools

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note16.json'))
g = n["evidence"][0]["json"]
bases = g["bases"]; probes = g["probes"]; target = g["target"]; want = g["answer_sha256"]
print("bases", bases)

def digits(value, bases):
    d = []
    v = value
    for b in bases:
        d.append(v % b)
        v //= b
    assert v == 0, v
    return d

def value_of(d, bases):
    v = 0; mul = 1
    for di, b in zip(d, bases):
        v += di * mul
        mul *= b
    return v

# collect d vectors for probes
D = [digits(v, bases) for v, e in probes]
E = [e for v, e in probes]
print("probe0 d:", D[0], "e:", E[0])
k = len(bases)
# find permutation mapping: e[i] = d[p[i]]
# build candidate sets per e-index
cand = []
for i in range(k):
    s = set(range(k))
    for d, e in zip(D, E):
        s &= {j for j in range(k) if d[j] == e[i]}
    cand.append(s)
    print(i, "cands", sorted(s))
# assign a consistent permutation (bijection)
def backtrack(i, used, perm):
    if i == k:
        return perm
    for j in sorted(cand[i]):
        if j in used:
            continue
        used.add(j); perm.append(j)
        r = backtrack(i + 1, used, perm)
        if r:
            return r
        perm.pop(); used.discard(j)
    return None

p = backtrack(0, set(), [])
print("perm (e[i] = d[p[i]]):", p)
# verify
ok = all([D[t][p[i]] for i in range(k)] == E[t] for t in range(len(D)))
print("verify:", ok)

# target: e -> d
dt = [None] * k
for i in range(k):
    dt[p[i]] = target[i]
val = value_of(dt, bases)
ans = str(val)
print("ANSWER:", ans)
print("sha match:", hashlib.sha256(ans.encode()).hexdigest() == want)
print("digits:", dt)
open('/home/thinh/ctf/bypassctf/scratch/ch52_n16_answer.txt', 'w').write(ans)
