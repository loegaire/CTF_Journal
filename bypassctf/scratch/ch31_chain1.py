import struct, zlib, hashlib

d = open('/home/thinh/ctf/bypassctf/scratch/ch31_archive.bin', 'rb').read()
N = len(d) // 512
secs = [d[i * 512:(i + 1) * 512] for i in range(N)]
by_seq = {}
for s in secs:
    if s[:4] != b"PLX4":
        continue
    seq, part, parts, size = struct.unpack('>HHHH', s[4:12])
    body = s[12:12 + size]
    by_seq.setdefault(seq, {})[part] = body

def blob(seq, order_mode="part"):
    parts = by_seq[seq]
    return b"".join(parts[k] for k in sorted(parts))

cands = ["recovered dispatch", "B32", "B32/A-F", "DISPATCH B32", "recovered dispatch B32"]
for prev in cands:
    cb = blob(1)
    ks = hashlib.shake_256(b"BA" + struct.pack(">I", 1) + prev.encode()).digest(len(cb))
    pt = bytes(a ^ b for a, b in zip(cb, ks))
    try:
        out = zlib.decompress(pt)
        print("HIT", prev, len(out), out[:80])
    except Exception as e:
        print("fail", prev, str(e)[:40])
# also try with 0-based seq or seq as u16
for enc in (struct.pack(">I", 1), struct.pack(">H", 1), struct.pack(">I", 0)):
    for prev in cands:
        cb = blob(1)
        ks = hashlib.shake_256(b"BA" + enc + prev.encode()).digest(len(cb))
        pt = bytes(a ^ b for a, b in zip(cb, ks))
        try:
            out = zlib.decompress(pt)
            print("HIT2", enc.hex(), prev, len(out))
        except Exception:
            pass
