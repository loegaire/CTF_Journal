import json, collections
n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note17.json'))
g1 = n["evidence"][0]["json"]; g2 = n["evidence"][1]["json"]
traces = g1["compound_traces"]
prog = g2["instructions"]
ops_c = collections.Counter(i[0] for t in traces for i in t["instructions"])
ops_p = collections.Counter(i[0] for i in prog)
print("calib opcodes:", dict(ops_c))
print("prog opcodes:", dict(ops_p))
print("n calib instr", sum(ops_c.values()), "n prog", len(prog))
# operand ranges for max opcodes
for op in sorted(set(list(ops_c) + list(ops_p))):
    a_vals = [i[1] for t in traces for i in t["instructions"] if i[0] == op] + [i[1] for i in prog if i[0] == op]
    b_vals = [i[2] for t in traces for i in t["instructions"] if i[0] == op] + [i[2] for i in prog if i[0] == op]
    print(f"op {op}: n={len(a_vals)} a[{min(a_vals)},{max(a_vals)}] b[{min(b_vals)},{max(b_vals)}] a<20:{sum(1 for x in a_vals if x<20)}/{len(a_vals)} b<20:{sum(1 for x in b_vals if x<20)}/{len(b_vals)}")
