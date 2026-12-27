import struct, json

d = open('/home/thinh/ctf/bypassctf/artifacts/fedra.img', 'rb').read()
print("size", len(d), "magic", d[:8])
# header after 8 bytes: two uint32? (bd07 0000 = 1981, 6705 0000 = 1383)
a, b = struct.unpack('<II', d[8:16])
print("hdr u32s:", a, b)
# JSON starts at 16
j = d[16:16 + b].decode() if b < 100000 else d[16:16+2000].decode()
print(j[:3000])
