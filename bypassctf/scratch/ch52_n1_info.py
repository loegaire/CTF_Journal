import json, hashlib, struct, hmac, zlib, base64
j = json.load(open('/home/thinh/ctf/bypassctf/artifacts/reservoir.txt'))
nb = j["notebook"]; salt = bytes.fromhex(nb["salt"]); pages = nb["pages"]

def unseal(n, prev):
    p = pages[n - 1]; key = hashlib.sha256(prev.encode() + salt).digest()
    body = base64.b64decode(p["body"]); stream = b""; ctr = 0
    while len(stream) < len(body):
        stream += hmac.new(key, struct.pack(">H", n) + struct.pack(">I", ctr), hashlib.sha256).digest(); ctr += 1
    return zlib.decompress(bytes(a ^ b for a, b in zip(body, stream)))

tok = "118b96c7e5f9b1decd189f4e6955a19baffb89e48e04ab35275c3614cf02c3ab"
note = json.loads(unseal(1, tok))
g = note["evidence"][0]["json"]
json.dump(g, open('/home/thinh/ctf/bypassctf/scratch/ch52_n1_graph.json', 'w'))
edges = g["edges"]
print("checkpoints:", g["checkpoints"])
print("colors:", sorted(set(e[7] for e in edges)))
print("edge records:", edges[:3])
print("period range:", min(e[8] for e in edges), max(e[8] for e in edges))
print("phase range:", min(e[9] for e in edges), max(e[9] for e in edges))
print("span range:", min(e[10] for e in edges), max(e[10] for e in edges))
print("toll range:", min(e[3] for e in edges), max(e[3] for e in edges))
print("dur range:", min(e[4] for e in edges), max(e[4] for e in edges))
print("energy range:", min(e[5] for e in edges), max(e[5] for e in edges))
print("risk range:", min(e[6] for e in edges), max(e[6] for e in edges))
print("params:", {k: v for k, v in g.items() if not isinstance(v, (list, dict))})
