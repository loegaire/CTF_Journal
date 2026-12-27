import struct, sys, zlib, hashlib, json

path = sys.argv[1]
with open(path, 'rb') as f:
    data = f.read()

chunks = {}
off = 12
while off + 8 <= len(data):
    cid = data[off:off+4]
    csz = struct.unpack('<I', data[off+4:off+8])[0]
    chunks[cid] = data[off+8:off+8+csz]
    off += 8 + csz + (csz & 1)

arc = chunks[b'nARC']
nsamp = len(arc)//2
samples = struct.unpack('<%dH' % nsamp, arc)
print("samples", nsamp, "first", samples[:8])

# low nibble each, high nibble first
out = bytearray()
for i in range(0, nsamp - 1, 2):
    hi = samples[i] & 0xF
    lo = samples[i+1] & 0xF
    out.append((hi << 4) | lo)
print("reconstructed bytes", len(out), "head", out[:64].hex())
open('arc_reconstructed.bin','wb').write(out)

# parse length-prefixed records
pos = 0
recs = []
while pos + 4 <= len(out):
    ln = struct.unpack('<I', out[pos:pos+4])[0]
    pos += 4
    if ln > len(out)-pos:
        print("bad length at", pos-4, ln, "remaining", len(out)-pos)
        break
    recs.append(out[pos:pos+ln])
    pos += ln
print("records", len(recs), "end pos", pos, "total len", len(out), "lens first20", [len(r) for r in recs[:20]])
print("lens all:", [len(r) for r in recs])
