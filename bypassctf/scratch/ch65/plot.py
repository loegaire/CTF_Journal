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
N = 45
grid = [[' '] * N for _ in range(N)]
for k in range(0, len(vals) - 1, 2):
    x, y = vals[k], vals[k + 1]
    grid[y % N][x % N] = '#'
for row in grid:
    print(''.join(row))
