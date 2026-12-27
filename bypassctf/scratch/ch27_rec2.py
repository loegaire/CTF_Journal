import json
j = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_n2.json'))
for i, c in enumerate(j["cases"]):
    print("=" * 12, i, c["record"])
    print("SPEC:", c["specification"][:1200])
    for o in c["observations"]:
        nm = o.get("name")
        js = o.get("json")
        print("   obs:", nm, json.dumps(js)[:200] if js else (list(o.keys()), len(o.get("base64", ""))))
