import json

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note9.json'))
ev = {e["name"]: e["json"] for e in n["evidence"]}
L = ev["left-register.json"]["records"]
R = ev["right-register.json"]["records"]
# transform: right[j] = s[j]*left[p[j]] + o[j]
p = [0, 4, 2, 1, 3]
s = [1, -1, 1, -1, 1]
o = [-179, 250, -204, -242, 18]

def T(sig):
    return [s[j] * sig[p[j]] + o[j] for j in range(5)]

matches = {}
for l in L:
    ts = T(l["signature"])
    cands = []
    for r in R:
        agree = sum(1 for j in range(5) if ts[j] == r["signature"][j])
        if agree >= 4:
            cands.append((r["id"], agree))
    matches[l["id"]] = cands
    print(l["id"], "->", cands)

# verify 1-1
lids = sorted(matches)
rids = [matches[k][0][0] for k in lids]
print("unique right ids:", len(set(rids)) == len(rids))
ans = ",".join(f"{k}:{matches[k][0][0]}" for k in lids)
open('/home/thinh/ctf/bypassctf/scratch/ch52_n9_answer.txt', 'w').write(ans)
print("ANSWER:", ans)
