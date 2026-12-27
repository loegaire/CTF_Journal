import struct
from collections import defaultdict, Counter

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
edges = [(vals[k], vals[k+1]) for k in range(0, len(vals)-1, 2)]
print("edges", len(edges), edges[:10])
deg = Counter()
for a, b in edges:
    deg[a] += 1; deg[b] += 1
odd = [n for n, d in deg.items() if d % 2]
print("odd degree", odd)
# also if triples form triangles?
tris = [(vals[k], vals[k+1], vals[k+2]) for k in range(0, len(vals)-2, 3)]
print("triples", len(tris), tris[:5])
