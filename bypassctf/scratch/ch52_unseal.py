import json, hashlib, struct, hmac, zlib, base64, sys

j = json.load(open('/home/thinh/ctf/bypassctf/artifacts/reservoir.txt'))
nb = j["notebook"]; salt = bytes.fromhex(nb["salt"]); pages = nb["pages"]

def unseal(n, prev):
    p = pages[n - 1]; key = hashlib.sha256(prev.encode() + salt).digest()
    body = base64.b64decode(p["body"]); stream = b""; ctr = 0
    while len(stream) < len(body):
        stream += hmac.new(key, struct.pack(">H", n) + struct.pack(">I", ctr), hashlib.sha256).digest(); ctr += 1
    out = zlib.decompress(bytes(a ^ b for a, b in zip(body, stream)))
    ok = hashlib.sha256(out).hexdigest() == p["sha256"]
    return out, ok

if __name__ == "__main__":
    n = int(sys.argv[1]); prev = open(sys.argv[2]).read().strip()
    out, ok = unseal(n, prev)
    print("note", n, "sha_ok", ok, "len", len(out))
    if not ok:
        sys.exit(1)
    open(f'/home/thinh/ctf/bypassctf/scratch/ch52_note{n}.json', 'wb').write(out)
    note = json.loads(out)
    print("KEYS:", list(note.keys()))
    print("DESC:", note.get("description", note.get("text", ""))[:2000])
    ev = note.get("evidence", [])
    for it in ev:
        print("EVIDENCE:", it.get("name"), list(it.keys()))
        js = it.get("json")
        if isinstance(js, dict):
            for k, v in js.items():
                print("   ", k, ":", json.dumps(v)[:250] if not isinstance(v, (list, dict)) else f"{type(v).__name__}[{len(v)}]")
        elif js is not None:
            print("   json:", json.dumps(js)[:300])
        for k, v in it.items():
            if k not in ("name", "json"):
                print("   ", k, "=", str(v)[:400])
