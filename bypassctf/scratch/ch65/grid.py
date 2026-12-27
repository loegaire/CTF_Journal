import struct, itertools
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

perm = [d - 200 for d in delays[1:9]]
print("perm", perm)
vals = delays[9:]
print("len vals", len(vals))
# try grid 15x8 with column perm
G = [vals[r*8:(r+1)*8] for r in range(15)]
for direction in (0, 1):
    # reorder columns: new order = perm (1-based)
    cols = [perm.index(c+1) for c in range(8)] if direction == 0 else [perm[c]-1 for c in range(8)]
    rows = [[row[c] for c in cols] for row in G]
    flat = [v for row in rows for v in row]
    s = ''.join(chr(64 + v) if v <= 26 else '#' for v in flat)
    print(direction, s)
# also try reading column-wise
for direction in (0, 1):
    cols = [perm.index(c+1) for c in range(8)] if direction == 0 else [perm[c]-1 for c in range(8)]
    rows = [[row[c] for c in cols] for row in G]
    flat = [rows[r][c] for c in range(8) for r in range(15)]
    s = ''.join(chr(64 + v) if v <= 26 else '#' for v in flat)
    print("col", direction, s)
