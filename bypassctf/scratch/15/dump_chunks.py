import struct, sys, zlib, hashlib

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

for name in (b'nIDX', b'nARC'):
    b = chunks[name]
    print(f"=== {name} len={len(b)} head={b[:64].hex()} ===")
    try:
        print("ascii head:", b[:200].decode('ascii','replace'))
    except Exception:
        pass

idx = chunks[b'nIDX']
arc = chunks[b'nARC']
print("\nIDX full hex:")
print(idx.hex())
print("\nIDX printable:")
import re
for m in re.finditer(rb'[ -~]{4,}', idx):
    print(m.start(), m.group())

# check zlib
for wbits in (15, -15, 47):
    try:
        d = zlib.decompress(arc, wbits)
        print(f"zlib wbits={wbits} decompressed len={len(d)} sha={hashlib.sha256(d).hexdigest()}")
        break
    except Exception as e:
        print(f"wbits={wbits} failed: {e}")

print("arc first 32:", arc[:32].hex(), arc[:16])
print("arc last 32:", arc[-32:].hex())
