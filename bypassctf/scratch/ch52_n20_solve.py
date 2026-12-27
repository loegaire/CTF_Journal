import json, sys
sys.setrecursionlimit(10000)

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note20.json'))
g = n["evidence"][0]["json"]
M = g["machines"]; jobs = g["jobs"]
NJ = len(jobs)
NOPS = [len(j) for j in jobs]
memo = {}

def gfun(counts, mr, jr):
    key = (counts, mr, jr)
    if key in memo:
        return memo[key]
    if all(counts[j] == NOPS[j] for j in range(NJ)):
        return 0
    best = 10 ** 18
    for j in range(NJ):
        if counts[j] == NOPS[j]:
            continue
        m, d = jobs[j][counts[j]]
        st = max(jr[j], mr[m])
        en = st + d
        nc = list(counts); nc[j] += 1
        nmr = list(mr); nmr[m] = en
        njr = list(jr); njr[j] = en
        v = max(en, gfun(tuple(nc), tuple(nmr), tuple(njr)))
        if v < best:
            best = v
    memo[key] = best
    return best

counts = (0,) * NJ; mr = (0,) * M; jr = (0,) * NJ
best_mk = gfun(counts, mr, jr)
print("best makespan", best_mk)
seq = []
seen_max = 0
while not all(counts[j] == NOPS[j] for j in range(NJ)):
    for j in range(NJ):
        if counts[j] == NOPS[j]:
            continue
        m, d = jobs[j][counts[j]]
        st = max(jr[j], mr[m])
        en = st + d
        nc = list(counts); nc[j] += 1
        nmr = list(mr); nmr[m] = en
        njr = list(jr); njr[j] = en
        if max(seen_max, en, gfun(tuple(nc), tuple(nmr), tuple(njr))) <= best_mk:
            seq.append(j)
            counts = tuple(nc); mr = tuple(nmr); jr = tuple(njr)
            seen_max = max(seen_max, en)
            break
    else:
        print("STUCK"); break
print("seq", seq, "len", len(seq))
ans = f"{best_mk}|" + ",".join(map(str, seq))
open('/home/thinh/ctf/bypassctf/scratch/ch52_n20_answer.txt', 'w').write(ans)
print("ANSWER:", ans)
