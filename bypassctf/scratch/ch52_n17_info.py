import json
n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note17.json'))
g1 = n["evidence"][0]["json"]; g2 = n["evidence"][1]["json"]
print("calib keys:", list(g1.keys()), "n traces", len(g1["compound_traces"]), "registers", g1["registers"])
t = g1["compound_traces"][0]
print("trace0 keys:", list(t.keys()) if isinstance(t, dict) else type(t))
print(json.dumps(t)[:800])
print("prog:", len(g2["instructions"]), json.dumps(g2["instructions"][:5]), "exported_terminal:", g2["exported_terminal"])
