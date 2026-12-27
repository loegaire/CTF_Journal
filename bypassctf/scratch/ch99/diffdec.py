p = '/home/thinh/ctf/bypassctf/artifacts/ch99/x/handout/capture.vcd'
t = 0
events = []
for line in open(p):
    line = line.strip()
    if line.startswith('#'):
        t = int(line[1:])
    elif line in ('1d', '0d'):
        events.append((t, int(line[0])))
B = 42633015
start = events[0][0]
nbits = (events[-1][0] - start) // B
idx = 0
bits = []
for k in range(nbits):
    tt = start + k * B + B // 2
    while idx + 1 < len(events) and events[idx + 1][0] <= tt:
        idx += 1
    bits.append(events[idx][1])

def bytes_from(bitlist, msb=True):
    out = bytearray()
    for k in range(0, len(bitlist) - 7, 8):
        b = 0
        for j in range(8):
            bit = bitlist[k + j]
            b = (b << 1) | bit if msb else b | (bit << j)
        out.append(b)
    return bytes(out)

def sc(b):
    return sum(1 for x in b if 32 <= x < 127) / len(b)

for msb in (True, False):
    bs = bytes_from(bits, msb)
    cands = {}
    cands['xor_prev'] = bytes([bs[0]] + [bs[i] ^ bs[i-1] for i in range(1, len(bs))])
    cands['xor_next'] = bytes([bs[i] ^ bs[i+1] for i in range(len(bs)-1)])
    acc = 0; out = bytearray()
    for x in bs:
        acc ^= x; out.append(acc)
    cands['prefix_xor'] = bytes(out)
    cands['xor_half'] = bytes([bs[i] ^ bs[i + len(bs)//2] for i in range(len(bs)//2)])
    for n, b in cands.items():
        s = b.decode('latin1')
        print(("msb" if msb else "lsb"), n, round(sc(b), 2), repr(s[:70]))
