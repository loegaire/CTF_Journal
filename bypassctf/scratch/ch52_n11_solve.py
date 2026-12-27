import json, sys, itertools

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note11.json'))
print("DESC:", n["description"][:400])
g = n["evidence"][0]["json"]
W = g["weights"]; CAP = g["capacity"]; INC = g["incompatibilities"]
print("weights:", W, "sum", sum(W), "cap", CAP)
print("incompat:", INC)
N = len(W)
inc = [set() for _ in range(N)]
for a, b in INC:
    inc[a].add(b); inc[b].add(a)

# lexicographically smallest sorted container-vector of k containers
best = [None]

def canonical(assign):
    bins = {}
    for i, b in enumerate(assign):
        bins.setdefault(b, []).append(i)
    vec = tuple(sorted(tuple(sorted(v)) for v in bins.values()))
    return vec

def search(k):
    # assign items one by one to bins 0..k-1 (symmetry: new bin must be next unused)
    assign = [-1] * N
    loads = [0] * k
    members = [set() for _ in range(k)]
    bestv = [None]

    def rec(i, usedbins):
        if i == N:
            if usedbins == k:
                v = canonical(assign)
                if bestv[0] is None or v < bestv[0]:
                    bestv[0] = v
                    print("  k", k, "candidate", v, file=sys.stderr)
            return
        # try bins 0..min(usedbins, k-1)
        for b in range(min(usedbins + 1, k)):
            if loads[b] + W[i] > CAP:
                continue
            if any(x in inc[i] for x in members[b]):
                continue
            assign[i] = b
            loads[b] += W[i]; members[b].add(i)
            rec(i + 1, max(usedbins, b + 1))
            loads[b] -= W[i]; members[b].remove(i)
            assign[i] = -1

    rec(0, 0)
    return bestv[0]

for k in range(1, N + 1):
    print("try k", k, file=sys.stderr)
    v = search(k)
    if v:
        print("FOUND k", k, v)
        ans = f"{k}|" + ";".join(",".join(map(str, c)) for c in v)
        print("ANSWER:", ans)
        open('/home/thinh/ctf/bypassctf/scratch/ch52_n11_answer.txt', 'w').write(ans)
        break
