import json
j = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_n1.json'))
obs = j["cases"][0]["observations"][0]["json"]
print("keys:", list(obs.keys()))
for k, v in obs.items():
    if k == "probes":
        print("probes:", len(v), "lens", [len(p[0]) for p in v])
    else:
        print(k, ":", json.dumps(v)[:600])
