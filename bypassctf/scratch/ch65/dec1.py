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

def to_letter(n):
    return chr(65 + n % 26)

# 1 cumsum mod 26
cs = 0; out = []
for v in vals:
    cs = (cs + v) % 26
    out.append(to_letter(cs))
print("cumsum mod26:", ''.join(out))
# 2 cumsum mod 44 -> 1..44 -> letter if <=26
cs = 0; out = []
for v in vals:
    cs = (cs + v) % 44
    out.append(chr(64 + cs) if 1 <= cs <= 26 else '.')
print("cumsum mod44:", ''.join(out))
# 3 diff mod 26
out = []
for a, b in zip(vals, vals[1:]):
    out.append(chr(65 + abs(b - a) % 26))
print("absdiff mod26:", ''.join(out))
# 4 pairs as (x,y) -> sum / diff
out = []
for a, b in zip(vals[0::2], vals[1::2]):
    out.append(chr(65 + (a + b) % 26))
print("pairsum mod26:", ''.join(out))
out = []
for a, b in zip(vals[0::2], vals[1::2]):
    out.append(chr(65 + abs(a - b) % 26))
print("pairdiff mod26:", ''.join(out))
