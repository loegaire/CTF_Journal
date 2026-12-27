import json
n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note15.json'))
print("DESC:\n", n["description"])
g = n["evidence"][0]["json"]
items = g["items"]
print("budgets", g["budgets"], "n items", len(items))
print(json.dumps(items[:5]))
print("benefit range:", min(i["benefit"] for i in items), max(i["benefit"] for i in items))
print("costs sample:", [i.get("costs", i.get("cost")) for i in items[:5]])
print("keys:", list(items[0].keys()))
