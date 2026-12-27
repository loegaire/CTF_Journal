import json
j = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_n1.json'))
c = j["cases"][0]
print("SPEC:\n", c["specification"])
for o in c["observations"]:
    print("=" * 10, o["name"])
    print(json.dumps(o.get("json"), indent=1)[:3000])
