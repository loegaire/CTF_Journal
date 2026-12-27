import pickle, hashlib, struct, zlib, itertools

asts = dict(pickle.load(open('/home/thinh/ctf/bypassctf/scratch/jackson_asts.pkl', 'rb')))
ct1 = asts[1]

def trydec(prev, seq=1):
    st = hashlib.shake_256(b"BT" + struct.pack(">I", seq) + prev).digest(len(ct1))
    pt = bytes(a ^ b for a, b in zip(ct1, st))
    try:
        return zlib.decompress(pt)
    except Exception:
        return None

base = ["B32", "A-F", "B32 A-F", "B32/A-F", "B32 / A-F", "DISPATCH B32", "DISPATCH B32 / A-F",
        "dispatch", "DISPATCH", "recovered dispatch", "recovered", "dispatched",
        "B32-A-F", "B32:A-F", "B 32", "B-32", "b32 a-f", "B32 AF", "A-F B32", "B32 r A-F",
        "B32 288", "288", "H-F", "B32 H-F"]
vals = [921, 784, 1568, 980, 980, 3332, 8036, 2548, 5096, 5684, 5096, 1960, 1764, 1960, 196]
cands = set(base)
for v in vals:
    cands.add(str(v))
    cands.add(f"{v:05d}")
    cands.add(f"{v:04d}")
cands.add("\n".join(str(v) for v in vals))
cands.add(" ".join(str(v) for v in vals))
cands.add(",".join(str(v) for v in vals))
hits = []
for c in sorted(cands):
    for b in (c.encode(), c.upper().encode(), c.lower().encode()):
        r = trydec(b)
        if r:
            hits.append((c, r[:100]))
print("hits:", hits[:5])
if not hits:
    print("no hits among", len(cands), "candidates")
