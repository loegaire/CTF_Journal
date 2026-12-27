import struct
d = open('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg','rb').read()
i = 2
print("len", len(d))
while i < len(d) - 1:
    if d[i] != 0xFF:
        print("non-marker at", i, d[i:i+8].hex()); break
    m = d[i+1]
    if m in (0xD8, 0xD9, 0x01) or 0xD0 <= m <= 0xD7:
        print(f"marker FF{m:02X} at {i}")
        i += 2
        if m == 0xD9:
            break
        continue
    ln = struct.unpack('>H', d[i+2:i+4])[0]
    print(f"marker FF{m:02X} at {i} len {ln} : {d[i+4:i+4+min(ln-2,40)]!r}")
    if m == 0xDA:
        print("SOS: scan data follows")
        break
    i += 2 + ln
