import json, base64, hashlib, zlib, struct

d = open('/home/thinh/ctf/bypassctf/artifacts/winter_protocol.txt').read()
nl = d.index("\n")
j = json.loads(d[:nl])
lines = d[nl + 1:].strip().split("\n")
recs = {}
for ln in lines:
    if not ln.strip(): continue
    a, b = ln.split("|", 1)
    recs[int(a)] = b

def unseal(seq, prev):
    ct = base64.b85decode(recs[seq])
    ks = hashlib.shake_256(b"WP" + struct.pack(">I", seq) + prev.encode()).digest(len(ct))
    pt = bytes(a ^ b for a, b in zip(ct, ks))
    return zlib.decompress(pt)

a1 = open('/home/thinh/ctf/bypassctf/scratch/ch27_c1_answer.txt').read()
a2 = open('/home/thinh/ctf/bypassctf/scratch/ch27_c2_answer.txt').read().strip()
prev = a1 + "\n" + a2
print("prev len", len(prev))
out = unseal(2, prev)
j2 = json.loads(out)
print("batch", j2.get("batch"), "cases", [c["record"] for c in j2["cases"]])
open('/home/thinh/ctf/bypassctf/scratch/ch27_n2.json', 'wb').write(out)
open('/home/thinh/ctf/bypassctf/scratch/ch27_prev.txt', 'w').write(prev)
