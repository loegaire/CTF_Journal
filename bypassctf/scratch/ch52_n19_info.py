import json
n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note19.json'))
print("DESC:\n", n["description"])
g = n["evidence"][0]["json"]
for k, v in g.items():
    print("=" * 4, k)
    print(json.dumps(v)[:1000])
