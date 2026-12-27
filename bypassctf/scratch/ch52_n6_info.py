import json
n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note6.json'))
g = n["evidence"][0]["json"]
print("leaves:", g["leaves"][:8], "n", len(g["leaves"]))
print("replicates len:", len(g["replicates"]))
print("rep sample:", json.dumps(g["replicates"][:10]))
print("rep keys:", list(g["replicates"][0].keys()) if isinstance(g["replicates"][0], dict) else type(g["replicates"][0]))
