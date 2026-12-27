import struct
p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
data = open(p, 'rb').read()
i = 8; delays = []
while i < len(data):
    ln = struct.unpack('>I', data[i:i+4])[0]
    typ = data[i+4:i+8].decode('latin1')
    body = data[i+8:i+8+ln]
    if typ == 'fcTL':
        seq, w, h, x, y, dn, dd, dispose, blend = struct.unpack('>IIIIIHHBB', body[:26])
        delays.append(dn)
    i += 12 + ln
vals = delays[9:]
for off in (0, 1):
    vs = [v - off for v in vals]
    ok = True
    out = bytearray()
    for k in range(0, len(vs) - 2, 3):
        c, d, e = vs[k], vs[k + 1], vs[k + 2]
        v = c + d * 45 + e * 45 * 45
        if v > 0xFFFF:
            ok = False; break
        out += struct.pack('>H', v)
    print("off", off, "ok", ok, out[:64] if ok else "fail")
