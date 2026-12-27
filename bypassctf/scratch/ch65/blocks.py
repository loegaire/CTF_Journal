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
for k in range(3):
    blk = vals[k * 40:(k + 1) * 40]
    print(k, "distinct", len(set(blk)), "sorted:", sorted(blk))
a, b, c = vals[:40], vals[40:80], vals[80:120]
print("same set:", set(a) == set(b) == set(c))
# find mapping a->b and a->c positions
pos = {v: i for i, v in enumerate(a)}
print("b as positions of a:", [pos[v] for v in b])
print("c as positions of a:", [pos[v] for v in c])
