import struct, zlib, json

d = open('/home/thinh/ctf/bypassctf/scratch/ch31_archive.bin', 'rb').read()
N = len(d) // 512
secs = [d[i * 512:(i + 1) * 512] for i in range(N)]
# PLX4 sectors
by_seq = {}
crc_bad = 0
cnt = 0
for i, s in enumerate(secs):
    if s[:4] != b"PLX4":
        continue
    seq, part, parts, size = struct.unpack('>HHHH', s[4:12])
    body = s[12:12 + size]
    crc_stored = struct.unpack('>I', s[12 + size:12 + size + 4])[0]
    calc = zlib.crc32(s[:12 + size]) & 0xffffffff
    if calc != crc_stored:
        crc_bad += 1
    by_seq.setdefault(seq, {})[part] = body
    cnt += 1
print("PLX4 sectors", cnt, "crc_bad", crc_bad, "sequences", len(by_seq))
seqs = sorted(by_seq)
print("seq range:", seqs[0], seqs[-1])
for sq in seqs[:3]:
    parts = by_seq[sq]
    print("seq", sq, "parts", len(parts), "sizes", [len(parts[k]) for k in sorted(parts)], "parts field", parts and None)
# assemble and try inflate
files = []
for sq in seqs:
    parts = by_seq[sq]
    ks = sorted(parts)
    blob = b"".join(parts[k] for k in ks)
    try:
        out = zlib.decompress(blob)
        files.append((sq, out))
    except Exception as ex:
        print("seq", sq, "inflate fail", str(ex)[:40], "blob len", len(blob), blob[:16])
print("inflated blocks:", len(files), "sizes:", [len(f[1]) for f in files][:10])
if files:
    print(files[0][1][:300])
