import json
from z3 import *

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note15.json'))
g = n["evidence"][0]["json"]
items = g["items"]; B = g["budgets"]
N = len(items)
x = [Int(f"x{i}") for i in range(N)]
opt = Optimize()
for i in range(N):
    opt.add(x[i] >= 0, x[i] <= 1)
for d in range(3):
    opt.add(Sum([x[i] * items[i]["costs"][d] for i in range(N)]) <= B[d])
opt.maximize(Sum([x[i] * items[i]["value"] for i in range(N)]))
print("check", opt.check())
m = opt.model()
val = sum(m.eval(x[i]).as_long() * items[i]["value"] for i in range(N))
print("z3 optimum value:", val)
sel = [items[i]["id"] for i in range(N) if m.eval(x[i]).as_long() == 1]
print("z3 sel:", sel)
print("costs:", [sum(items[i]["costs"][d] for i in range(N) if m.eval(x[i]).as_long() == 1) for d in range(3)])
# value of our answer
ours = ['B01','B03','B07','B09','B10','B11','B16','B19','B20','B22']
idv = {it["id"]: it for it in items}
print("ours value:", sum(idv[i]["value"] for i in ours), "costs:", [sum(idv[i]["costs"][d] for i in ours) for d in range(3)])
