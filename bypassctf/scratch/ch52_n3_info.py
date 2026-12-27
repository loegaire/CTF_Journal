import json
n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note3.json'))
print("DESC:\n", n["description"])
g = n["evidence"][0]["json"]
for k, v in g.items():
    print("=" * 4, k, json.dumps(v)[:1500])
