import struct, json, zlib, hashlib

d = open('/home/thinh/ctf/bypassctf/artifacts/fedra.img', 'rb').read()
meta = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch31_meta.json'))
cal = meta["calibration"]
# derive bit permutation + XOR mask: physical = P(logical) ^ M ; logical 0 -> M
M = None
for lg, ph in cal:
    if lg == 0:
        M = ph
        break
print("M =", M)
P = {}
for lg, ph in cal:
    if lg != 0 and (lg & (lg - 1)) == 0:  # power of two
        bit = lg.bit_length() - 1
        p = ph ^ M
        if p & (p - 1) != 0:
            print("WARN non-power", lg, ph, p)
        P[bit] = p.bit_length() - 1
print("bit perm:", P)
# verify with all calibration pairs
def permute(x):
    y = 0
    for i in range(16):
        if (x >> i) & 1:
            y |= 1 << P[i]
    return y
ok = True
for lg, ph in cal:
    if (permute(lg) ^ M) != ph:
        ok = False
        print("mismatch", lg, ph, permute(lg) ^ M)
print("wiring verify:", ok)
invP = {v: k for k, v in P.items()}
def to_logical(ph):
    x = ph ^ M
    y = 0
    for i in range(16):
        if (x >> i) & 1:
            y |= 1 << invP[i]
    return y
# parse records
off = 16 + int.from_bytes(d[12:16], 'little')  # wrong: json len at 8:12
jlen = int.from_bytes(d[8:12], 'little')
nrec = int.from_bytes(d[12:16], 'little')
print("jlen", jlen, "nrec", nrec)
off = 16 + jlen
print("records start", off, "records bytes", len(d) - off, (len(d) - off) / 1040)
recs = []
for ri in range(nrec):
    hdr = d[off:off + 12]
    magic = hdr[:4]
    if magic != b"BSEC":
        print("BAD MAGIC at rec", ri, off)
        break
    tag, gen, kind, reserved, bsize = struct.unpack('<HHBBH', hdr[4:12])
    body = d[off + 12:off + 12 + bsize]
    crc_stored = int.from_bytes(d[off + 12 + bsize:off + 12 + bsize + 4], 'little')
    calc = zlib.crc32(hdr + body) & 0xffffffff
    recs.append({"i": ri, "off": off, "tag": tag, "gen": gen, "kind": kind, "reserved": reserved, "bsize": bsize, "crc_ok": calc == crc_stored, "body": body})
    off += 12 + bsize + 4
print("parsed", len(recs), "off end", off, "file", len(d))
from collections import Counter
print("kinds:", Counter(r["kind"] for r in recs))
print("crc_ok:", Counter(r["crc_ok"] for r in recs))
print("bsize:", Counter(r["bsize"] for r in recs))
print("gens:", Counter(r["gen"] for r in recs).most_common(10))
# kind 5 roots
for r in recs:
    if r["kind"] == 5 and r["crc_ok"]:
        print("kind5 rec", r["i"], "tag", r["tag"], "gen", r["gen"], "logical", to_logical(r["tag"]))
import pickle
pickle.dump({"recs": recs, "P": P, "M": M, "invP": invP}, open('/home/thinh/ctf/bypassctf/scratch/ch31_parsed.pkl', 'wb'))
