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
alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"
def dec(vals, off):
    out = bytearray()
    vs = [v - off for v in vals]
    for k in range(0, len(vs) - 1, 2):
        v = vs[k] + vs[k + 1] * 45
        if v > 0xFFFF:
            return None
        out += struct.pack('>H', v)
    return bytes(out)
for off in (0, 1):
    r = dec(vals, off)
    print("off", off, "->", None if r is None else r[:60])
