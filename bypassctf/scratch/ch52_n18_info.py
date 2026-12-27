import json
n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note18.json'))
print("DESC FULL:\n", n["description"])
for ev in n["evidence"]:
    print("=" * 8, ev["name"])
    g = ev["json"]
    for k, v in g.items():
        print("  ", k, ":", json.dumps(v)[:400])
