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
    out = zlib.decompress(pt)
    ok = hashlib.sha256(out).hexdigest() == p["sha256"]
    return out, ok

tok = "118b96c7e5f9b1decd189f4e6955a19baffb89e48e04ab35275c3614cf02c3ab"
out, ok = unseal(1, tok)
note = json.loads(out)
print("note keys:", list(note.keys()))
for k, v in note.items():
    s = json.dumps(v)
    print("=" * 4, k, len(s))
    print(s[:1200])
