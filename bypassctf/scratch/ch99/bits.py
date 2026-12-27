p = '/home/thinh/ctf/bypassctf/artifacts/ch99/x/handout/capture.vcd'
t = 0
cur = 0
events = []
for line in open(p):
    line = line.strip()
    if line.startswith('#'):
        t = int(line[1:])
    elif line == '1d':
        cur = 1; events.append((t, 1))
    elif line == '0d':
        cur = 0; events.append((t, 0))
B = 42633015
start = events[0][0]
end = events[-1][0]
nbits = (end - start) // B
print("nbits", nbits)
# sample each bit at center
bits = []
idx = 0
for k in range(nbits):
    tt = start + k * B + B // 2
    while idx + 1 < len(events) and events[idx + 1][0] <= tt:
        idx += 1
    bits.append(events[idx][1])
s = ''.join(map(str, bits))
print("bits head:", s[:200])
print("bits tail:", s[-100:])
# count ones
print("ones", s.count('1'), "zeros", s.count('0'))
# try byte groupings msb/lsb
def bytes_from(bits, msb=True):
    out = bytearray()
    for k in range(0, len(bits) - 7, 8):
        b = 0
        for j in range(8):
            bit = bits[k + j]
            b = (b << 1) | bit if msb else b | (bit << j)
        out.append(b)
    return bytes(out)
for msb in (True, False):
    b = bytes_from(bits, msb)
    print("msb" if msb else "lsb", len(b), repr(b[:60]))
