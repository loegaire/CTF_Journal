import struct
from collections import Counter

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
data = open(p, 'rb').read()
i = 8
delays = []
while i < len(data):
    ln = struct.unpack('>I', data[i:i+4])[0]
    typ = data[i+4:i+8].decode('latin1')
    body = data[i+8:i+8+ln]
    if typ == 'fcTL':
        seq, w, h, x, y, dn, dd, dispose, blend = struct.unpack('>IIIIIHHBB', body[:26])
        delays.append((dn, w, h, x, y))
    i += 12 + ln
dn = [d[0] for d in delays]
print("first", dn[:12])
print("unique w/h/x/y:", set((d[1], d[2], d[3], d[4]) for d in delays))
vals = dn[9:]
print("n vals", len(vals), "min", min(vals), "max", max(vals))
print("counter top:", Counter(vals).most_common(10))
# try mapping 1..26 -> letters
def m(v):
    return chr(64 + v) if 1 <= v <= 26 else ('?' if v > 26 else '_')
print(''.join(m(v) for v in vals))
# distribution per range
print("1-26:", sum(1 for v in vals if v <= 26), "27-44:", sum(1 for v in vals if v > 26))
