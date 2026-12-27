import json
j = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_n1.json'))
print("keys:", list(j.keys()), "batch", j.get("batch"))
cs = j["cases"]
print("n cases:", len(cs))
for i, c in enumerate(cs):
    print("=" * 10, i, c.get("record"))
    print("SPEC:", c.get("specification", "")[:600])
    print("keys:", list(c.keys()))
    ob = c.get("observations", [])
    for o in ob:
        print("  obs:", o.get("name"), json.dumps(o.get("json"))[:200] if "json" in o else list(o.keys()))
