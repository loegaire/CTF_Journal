import struct
from collections import defaultdict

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
pos = defaultdict(list)
for k, v in enumerate(vals):
    pos[v].append(k)
for v in sorted(pos)[:20]:
    print(v, pos[v], "diffs", [pos[v][j+1] - pos[v][j] for j in range(2)])
