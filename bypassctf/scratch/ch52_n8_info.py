import json
n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note8.json'))
g = n["evidence"][0]["json"]
items = g["items"]
print("items:", len(items), json.dumps(items[:5]))
print("total_mass", g["total_mass"], "total_flux", g["total_flux"], "class_counts", g["class_counts"])
import collections
cc = collections.Counter(it["class"] if isinstance(it, dict) else it[-1] for it in items)
print("class dist:", cc)
