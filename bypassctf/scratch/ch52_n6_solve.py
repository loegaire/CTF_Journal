import json, collections

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note6.json'))
g = n["evidence"][0]["json"]
leaves = g["leaves"]
reps = g["replicates"]
# group by pair
by_pair = collections.defaultdict(list)
for a, b, v in reps:
    key = tuple(sorted((a, b)))
    by_pair[key].append(v)
print("pairs:", len(by_pair))
dist = {}
bad = 0
for key, vals in by_pair.items():
    cnt = collections.Counter(vals)
    top = cnt.most_common()
    if len(vals) != 7:
        print("weird count", key, len(vals))
    v, c = top[0]
    if c < 5:
        bad += 1
    dist[key] = v
print("pairs with majority<5:", bad)

parent = {l: l for l in leaves}
clusters = {l: {l} for l in leaves}
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x

hs = sorted(set(dist.values()))
print("distinct heights:", len(hs), hs[:10])
merges = []
for h in hs:
    pairs_h = [k for k, v in dist.items() if v == h]
    for (a, b) in pairs_h:
        ra, rb = find(a), find(b)
        if ra == rb:
            continue
        # merge
        new = clusters[ra] | clusters[rb]
        parent[rb] = ra
        clusters[ra] = new
        del clusters[rb]
        merges.append((h, sorted(new)))
print("merges:", len(merges))
for h, cl in merges[:5]:
    print(h, cl)
ans = ";".join(f"{h}:{','.join(cl)}" for h, cl in merges)
open('/home/thinh/ctf/bypassctf/scratch/ch52_n6_answer.txt', 'w').write(ans)
print("len", len(ans))
print(ans[:300])
print("last:", ans[-300:])
