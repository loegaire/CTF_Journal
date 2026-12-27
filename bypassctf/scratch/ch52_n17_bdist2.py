import json, collections
n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note17.json'))
g1 = n["evidence"][0]["json"]; g2 = n["evidence"][1]["json"]
traces = g1["compound_traces"]; prog = g2["instructions"]
allins = [i for t in traces for i in t["instructions"]] + prog
for op in (28, 82, 101, 104, 133, 170, 249):
    ins = [i for i in allins if i[0] == op]
    eq = sum(1 for i in ins if i[1] == i[2])
    odd = sum(1 for i in ins if i[2] % 2 == 1)
    bs = [i[2] for i in ins]
    print(f"op {op}: n={len(ins)} a==b:{eq} odd_b:{odd}/{len(ins)} b0..23:{sum(1 for b in bs if b<24)}")
