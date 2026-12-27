import struct, sys, zlib, hashlib, json

path = sys.argv[1]
with open(path, 'rb') as f:
    data = f.read()
chunks = {}
off = 12
while off + 8 <= len(data):
    cid = data[off:off+4]; csz = struct.unpack('<I', data[off+4:off+8])[0]
    chunks[cid] = data[off+8:off+8+csz]
    off += 8 + csz + (csz & 1)
arc = chunks[b'nARC']
nsamp = len(arc)//2
samples = struct.unpack('<%dH' % nsamp, arc)
out = bytearray()
for i in range(0, nsamp - 1, 2):
    out.append(((samples[i] & 0xF) << 4) | (samples[i+1] & 0xF))
pos = 0; recs = []
while pos + 4 <= len(out):
    ln = struct.unpack('<I', out[pos:pos+4])[0]; pos += 4
    recs.append(bytes(out[pos:pos+ln])); pos += ln

def dec(seq, ct, previous):
    key = hashlib.shake_256(b'NR' + struct.pack('>I', seq) + previous.encode('utf-8')).digest(len(ct))
    pt = bytes(a ^ b for a, b in zip(ct, key))
    try:
        d = zlib.decompress(pt)
        return d
    except Exception as e:
        return None

r = recs[0]
d = dec(1, r, "recovered dispatch")
print("rec1 dec:", None if d is None else len(d))
if d is not None:
    print(d[:2000].decode('utf-8','replace'))
    open('rec01.json','wb').write(d)

# Also test variations of previous: maybe exact bytes, with trailing newline, etc.
for prev in ["recovered dispatch", "recovered dispatch\n", "recovered dispatch ", "RECOVERED DISPATCH"]:
    d = dec(1, r, prev)
    print(repr(prev), None if d is None else (len(d), d[:80]))
