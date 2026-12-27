import json, base64, hashlib, zlib

d = open('/home/thinh/ctf/bypassctf/artifacts/winter_protocol.txt').read()
nl = d.index("\n")
j = json.loads(d[:nl])
lines = d[nl + 1:].strip().split("\n")
recs = {}
for ln in lines:
    if not ln.strip():
        continue
    a, b = ln.split("|", 1)
    recs[int(a)] = b
print("records:", len(recs), "keys", sorted(recs)[:5], sorted(recs)[-3:])

prev = open('/home/thinh/ctf/bypassctf/scratch/ch27_dispatch.txt').read().strip()

def dec(seq, prev, ct_b85):
    import struct
    ct = base64.b85decode(ct_b85)
    ks = hashlib.shake_256(b"WP" + struct.pack(">I", seq) + prev.encode()).digest(len(ct))
    pt = bytes(a ^ b for a, b in zip(ct, ks))
    return zlib.decompress(pt)

try:
    out = dec(1, prev, recs[1])
    print("OK seq1:", len(out), out[:300])
    open('/home/thinh/ctf/bypassctf/scratch/ch27_n1.json', 'wb').write(out)
except Exception as e:
    print("fail:", e)
    # try variants
    for prev2 in (prev, prev + "\n", prev.lower(), prev.upper()):
        try:
            out = dec(1, prev2, recs[1])
            print("HIT variant", prev2[:30], len(out), out[:200]); break
        except Exception as ee:
            pass
