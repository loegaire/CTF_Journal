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

def bits_to_bytes(bits):
    out = bytearray()
    for k in range(0, len(bits) - 7, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[k + j]
        out.append(b)
    return bytes(out)

for name, bits in [
    ("parity", [v & 1 for v in vals]),
    ("gt22", [1 if v > 22 else 0 for v in vals]),
    ("gt30", [1 if v > 30 else 0 for v in vals]),
]:
    b = bits_to_bytes(bits)
    print(name, len(b), repr(b[:40]))
# also: differences sign
bits = [1 if b > a else 0 for a, b in zip(vals, vals[1:])]
print("upsign", repr(bits_to_bytes(bits)[:30]))
