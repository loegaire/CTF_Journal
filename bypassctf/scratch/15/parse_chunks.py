import struct, sys, json

path = sys.argv[1]
with open(path, 'rb') as f:
    data = f.read()
print("file size", len(data))
print("RIFF magic", data[:4], "declared size", struct.unpack('<I', data[4:8])[0], "=> end", 8+struct.unpack('<I', data[4:8])[0])
print("form", data[8:12])
off = 12
while off + 8 <= len(data):
    cid = data[off:off+4]
    csz = struct.unpack('<I', data[off+4:off+8])[0]
    print(f"chunk @0x{off:x}: id={cid!r} size={csz} (0x{csz:x}) data@{off+8:#x}..{off+8+csz:#x}")
    if cid == b'nrly':
        print("NRYL RAW:")
        print(data[off+8:off+8+csz].decode('utf-8', 'replace'))
    if cid == b'data':
        # only print first/last few bytes
        print("data head:", data[off+8:off+8+32].hex())
        print("data tail:", data[off+8+csz-32:off+8+csz].hex())
    off += 8 + csz + (csz & 1)
print("ended at", off, "remaining bytes", len(data)-off)
if off < len(data):
    print("trailing head:", data[off:off+64].hex())
    print("trailing ascii:", data[off:off+64])
