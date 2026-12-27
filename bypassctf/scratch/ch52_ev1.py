import json, hashlib, struct, hmac, zlib, base64

j = json.load(open('/home/thinh/ctf/bypassctf/artifacts/reservoir.txt'))
nb = j["notebook"]
salt = bytes.fromhex(nb["salt"])
pages = nb["pages"]

def unseal(n, prev):
    p = pages[n - 1]
    key = hashlib.sha256(prev.encode() + salt).digest()
    body = base64.b64decode(p["body"])
    stream = b""
    ctr = 0
    while len(stream) < len(body):
        stream += hmac.new(key, struct.pack(">H", n) + struct.pack(">I", ctr), hashlib.sha256).digest()
        ctr += 1
    pt = bytes(a ^ b for a, b in zip(body, stream))
    return zlib.decompress(pt)

tok = "118b96c7e5f9b1decd189f4e6955a19baffb89e48e04ab35275c3614cf02c3ab"
note = json.loads(unseal(1, tok))
print("DESCRIPTION:\n", note["description"])
print()
ev = note["evidence"]
print("evidence items:", len(ev))
for item in ev:
    print("=" * 10, item.get("name"), list(item.keys()))
    js = item.get("json")
    if js is not None:
        if isinstance(js, dict):
            for k, v in js.items():
                print("   ", k, ":", (json.dumps(v)[:200] if not isinstance(v, (list, dict)) else f"{type(v).__name__} len={len(v)}"))
        else:
            print("   ", json.dumps(js)[:300])
    for k, v in item.items():
        if k not in ("name", "json"):
            print("   ", k, "=", str(v)[:600])
