import struct

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
data = open(p, 'rb').read()
i = 8
rows = []
while i < len(data):
    ln = struct.unpack('>I', data[i:i+4])[0]
    typ = data[i+4:i+8].decode('latin1')
    body = data[i+8:i+8+ln]
    if typ == 'fcTL':
        seq, w, h, x, y, dn, dd, dispose, blend = struct.unpack('>IIIIIHHBB', body[:26])
        rows.append((seq, dn, w, h, x, y))
    i += 12 + ln
for r in rows[:20]:
    print(r)
print("...")
for r in rows[-12:]:
    print(r)
from collections import Counter
print(Counter((r[2], r[3], r[4], r[5]) for r in rows))
