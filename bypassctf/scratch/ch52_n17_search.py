import json, itertools

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note17.json'))
g1 = n["evidence"][0]["json"]
traces = g1["compound_traces"]
NR = g1["registers"]

SMALL = [28, 82, 133, 249]
BIG = [101, 104, 170]
SMALL_OPS = ["ROL", "SWAP", "MIX", "XORMIX"]
BIG_OPS = ["XOR", "ADD", "MUL"]

def rotl(v, k):
    k %= 8
    return ((v << k) | (v >> (8 - k))) & 0xFF if k else v

def apply_ops(state, instrs, mapping, mulmode):
    r = list(state)
    for op, a, b in instrs:
        name = mapping[op]
        if name == "XOR":
            r[a] ^= b
        elif name == "ADD":
            r[a] = (r[a] + b) & 0xFF
        elif name == "ROL":
            r[a] = rotl(r[a], b)
        elif name == "MUL":
            if mulmode == "or1":
                m = b | 1
            elif mulmode == "oddelse1":
                m = b if b % 2 == 1 else 1
            elif mulmode == "plus1":
                m = (b | 1)
            r[a] = (r[a] * m) & 0xFF
        elif name == "SWAP":
            r[a], r[b] = r[b], r[a]
        elif name == "MIX":
            r[a] = (r[a] + r[b]) & 0xFF
        elif name == "XORMIX":
            r[a] ^= r[b]
    return r

befores = [bytes.fromhex(t["before"]) for t in traces]
afters = [bytes.fromhex(t["exported_after"]) for t in traces]

solutions = []
for sm in itertools.permutations(SMALL_OPS):
    for bg in itertools.permutations(BIG_OPS):
        mapping = dict(zip(SMALL, sm))
        mapping.update(dict(zip(BIG, bg)))
        for mulmode in ("or1", "oddelse1"):
            # simulate
            can_after = []
            ok = True
            for t, b in zip(traces, befores):
                can_after.append(apply_ops(b, t["instructions"], mapping, mulmode))
            # derive permutation: exported slot i <- canonical index j
            # candidate sets per export slot
            cands = []
            for i in range(NR):
                s = set(range(NR))
                for t in range(len(traces)):
                    e = afters[t][i]
                    s &= {j for j in range(NR) if can_after[t][j] == e}
                    if not s:
                        break
                if not s:
                    break
                cands.append(s)
            if len(cands) < NR or any(len(c) == 0 for c in cands):
                continue
            # find bijection
            perm = [None] * NR
            def bt(i, used):
                if i == NR:
                    return True
                for j in sorted(cands[i]):
                    if j in used:
                        continue
                    perm[i] = j
                    used.add(j)
                    if bt(i + 1, used):
                        return True
                    used.discard(j)
                    perm[i] = None
                return False
            if bt(0, set()):
                solutions.append((mapping, mulmode, perm, [len(c) for c in cands]))
                print("SOLUTION:", mapping, mulmode, "perm", perm)
print("total solutions:", len(solutions))
if solutions:
    json.dump([{"mapping": {str(k): v for k, v in s[0].items()}, "mulmode": s[1], "perm": s[2]} for s in solutions],
              open('/home/thinh/ctf/bypassctf/scratch/ch52_n17_sols.json', 'w'))
