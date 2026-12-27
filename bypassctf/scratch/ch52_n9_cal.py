import json, collections, itertools

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note9.json'))
ev = {e["name"]: e["json"] for e in n["evidence"]}
cal = ev["right-register.json"]["calibration"]
print("cal len", len(cal), "pair0:", cal[0])
# cal[i] = [vec_a, vec_b] - which is left(canonical) and which is right(transformed)?
# try treating cal[i][0] as canonical and cal[i][1] as transformed
for swap in (False, True):
    Ls = [c[1] if swap else c[0] for c in cal]
    Rs = [c[0] if swap else c[1] for c in cal]
    best = {}
    for j in range(5):
        for i in range(5):
            for s in (1, -1):
                offs = collections.Counter(Rs[k][j] - s * Ls[k][i] for k in range(len(cal)))
                o, cnt = offs.most_common(1)[0]
                if cnt >= 10:
                    best.setdefault(j, []).append((cnt, i, s, o))
    print("swap", swap, "candidate axes:")
    for j in range(5):
        print("  right axis", j, ":", best.get(j))
