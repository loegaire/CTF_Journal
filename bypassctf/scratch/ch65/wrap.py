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
perm = [d - 200 for d in delays[1:9]]

def wrap26(v):
    v = v % 26
    return chr(64 + (v if v else 26))

print("plain wrap:", ''.join(wrap26(v) for v in vals))
G = [vals[r*8:(r+1)*8] for r in range(15)]
for rev in (False, True):
    cols = [perm.index(c+1) for c in range(8)] if not rev else [perm[c]-1 for c in range(8)]
    rows = [[row[c] for c in cols] for row in G]
    flat = [v for row in rows for v in row]
    print("grid", rev, ''.join(wrap26(v) for v in flat))
    # column read
    flat2 = [rows[r][c] for c in range(8) for r in range(15)]
    print("gridcol", rev, ''.join(wrap26(v) for v in flat2))
