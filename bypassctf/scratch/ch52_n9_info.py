import json
n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note9.json'))
print("DESC:\n", n["description"])
for ev in n["evidence"]:
    print("=" * 8, ev["name"], list(ev.keys()))
    js = ev["json"]
    for k, v in js.items():
        print("  ", k, ":", json.dumps(v)[:600])
