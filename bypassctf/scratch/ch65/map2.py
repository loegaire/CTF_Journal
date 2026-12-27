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

def check(name, s):
    if any(k in s.lower() for k in ("bypass", "ctf{", "flag", "the ", "ladder")):
        print("HIT?", name, "|", s[:200])
    else:
        print("no", name, "|", s[:80])

check("chr32+v", ''.join(chr(32 + v) for v in vals))
check("chr64+v", ''.join(chr(64 + v) for v in vals))
check("chr96+v", ''.join(chr(96 + v) for v in vals))
# cumulative from 'B'
for start in (0, 64, 65, 96):
    out = []
    c = start
    for v in vals:
        c = (c + v) % 128
        out.append(chr(c) if 32 <= c < 127 else '.')
    check(f"cum{start}", ''.join(out))
# subtract from next
out = []
prev = 0
for v in vals:
    out.append(chr(32 + (v ^ prev) % 95))
    prev = v
check("xor", ''.join(out))
