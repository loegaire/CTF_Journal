import struct

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
data = open(p, 'rb').read()
i = 8
delays = []
while i < len(data):
    ln = struct.unpack('>I', data[i:i+4])[0]
    typ = data[i+4:i+8].decode('latin1')
    body = data[i+8:i+8+ln]
    if typ == 'fcTL':
        seq, w, h, x, y, dn, dd, dispose, blend = struct.unpack('>IIIIIHHBB', body[:26])
        delays.append(dn)
    i += 12 + ln
print("n delays", len(delays))
print(delays)
# try as ascii (pairs/values)
import string
def asc(v):
    return chr(v) if 32 <= v <= 126 else '.'
print("ascii1:", ''.join(asc(d) for d in delays))
# try diffs
print("diff:", [delays[i+1]-delays[i] for i in range(len(delays)-1)][:60])
