import struct, zlib, sys

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
data = open(p, 'rb').read()
print("size", len(data))
i = 8
chunks = []
while i < len(data):
    ln = struct.unpack('>I', data[i:i+4])[0]
    typ = data[i+4:i+8].decode('latin1')
    body = data[i+8:i+8+ln]
    chunks.append((typ, ln, body))
    i += 12 + ln
print("num chunks", len(chunks))
from collections import Counter
print(Counter(c[0] for c in chunks))
for typ, ln, body in chunks:
    if typ in ('tEXt', 'zTXt', 'iTXt', 'pHYs', 'tIME', 'eXIf'):
        print(typ, ln, body[:200])
# APNG fcTL delays
delays = []
for typ, ln, body in chunks:
    if typ == 'fcTL':
        seq, w, h, x, y, dn, dd, dispose, blend = struct.unpack('>IIIIIHHBB', body[:26])
        delays.append((dn, dd, dispose, blend))
print("fcTL count", len(delays), "unique delays", set(d[0] for d in delays), "dd", set(d[1] for d in delays))
print("dispose set", set(d[2] for d in delays), "blend set", set(d[3] for d in delays))
print("delays first 30:", [d[0] for d in delays[:30]])
