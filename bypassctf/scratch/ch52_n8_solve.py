import json, itertools

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note8.json'))
g = n["evidence"][0]["json"]
items = g["items"]
TM, TF = g["total_mass"], g["total_flux"]
CC = g["class_counts"]
byc = {}
for it in items:
    byc.setdefault(it["class"], []).append(it)

# enumerate per-class subsets of the required size
per = {}
for c, k in enumerate(CC):
    lst = byc[c]
    combos = []
    for comb in itertools.combinations(lst, k):
        combos.append((sum(x["mass"] for x in comb), sum(x["flux"] for x in comb), [x["id"] for x in comb]))
    per[c] = combos
    print("class", c, "k", k, "n", len(lst), "combos", len(combos))

# meet in middle: classes 0,1,2 vs 3,4
left = {}
for a in per[0]:
    for b in per[1]:
        for c in per[2]:
            key = (a[0] + b[0] + c[0], a[1] + b[1] + c[1])
            left.setdefault(key, []).append(a[2] + b[2] + c[2])
print("left keys", len(left))
found = []
for d in per[3]:
    for e in per[4]:
        key = (TM - d[0] - e[0], TF - d[1] - e[1])
        if key in left:
            for ids in left[key]:
                found.append(sorted(ids + d[2] + e[2]))
print("found:", len(found))
for f in found[:5]:
    print(f)
if len(found) == 1:
    ans = ",".join(found[0])
    open('/home/thinh/ctf/bypassctf/scratch/ch52_n8_answer.txt', 'w').write(ans)
    print("ANSWER:", ans)
