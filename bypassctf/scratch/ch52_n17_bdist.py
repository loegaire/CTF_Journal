import json, collections
n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note17.json'))
g1 = n["evidence"][0]["json"]; g2 = n["evidence"][1]["json"]
traces = g1["compound_traces"]; prog = g2["instructions"]
allins = [i for t in traces for i in t["instructions"]] + prog
for op in (28, 82, 133, 249, 101, 104, 170):
    bs = collections.Counter(i[2] for i in allins if i[0] == op)
    print("op", op, "b distinct", len(bs), "min", min(bs), "max", max(bs), "top", bs.most_common(5))
