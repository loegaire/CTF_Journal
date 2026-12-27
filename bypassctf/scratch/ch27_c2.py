import json
j = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch27_n1.json'))
c = j["cases"][1]
print("SPEC:\n", c["specification"])
for o in c["observations"]:
    if o.get("name") == "mural-card.json":
        print("CARD:", json.dumps(o.get("json"), indent=1)[:1500])
    elif o.get("name", "").startswith("tiles/"):
        pass
print("n obs:", len(c["observations"]), "first tile:", c["observations"][1]["name"], "keys:", list(c["observations"][1].keys()))
b = c["observations"][1].get("base64")
print("base64 len", len(b) if b else None, (b or "")[:80])
