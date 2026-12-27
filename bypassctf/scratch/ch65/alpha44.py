import struct, itertools, re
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

a = "ENDOFTHEWORLD"
b = "STILLMOVINGLADDERS"
c = "THELADDERTAX"
print(len(a), len(b), len(c), len(a) + len(b) + len(c))
cands = {
  "abc": a + b + c,
  "acb": a + c + b,
  "cab": c + a + b,
  "cba": c + b + a,
  "bca": b + c + a,
  "bac": b + a + c,
  "abc2": a + b + c.lower(),
}
for name, s in cands.items():
    for off in (0, 1):
        out = ''.join(s[v - off] if 0 <= v - off < len(s) else '?' for v in vals)
        print(name, off, out[:120])
