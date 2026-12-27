p = '/home/thinh/ctf/bypassctf/artifacts/ch99/x/handout/capture.vcd'
t = 0
ev = {'d': [], 'n': []}
for line in open(p):
    line = line.strip()
    if line.startswith('#'):
        t = int(line[1:])
    elif line in ('1d', '0d'):
        ev['d'].append((t, int(line[0])))
    elif line in ('1n', '0n'):
        ev['n'].append((t, int(line[0])))
B = 42633015
start = ev['d'][0][0]
end = ev['d'][-1][0]
nbits = (end - start) // B

def levels(events):
    vals = []
    idx = 0
    for k in range(nbits):
        tt = start + k * B + B // 2
        while idx + 1 < len(events) and events[idx + 1][0] <= tt:
            idx += 1
        vals.append(events[idx][1])
    return vals

bd = levels(ev['d'])
bn = levels(ev['n'])
for name, bl in [
    ('xor', [a ^ b for a, b in zip(bd, bn)]),
    ('and', [a & b for a, b in zip(bd, bn)]),
    ('or', [a | b for a, b in zip(bd, bn)]),
    ('d_or_notn', [a ^ (1 - b) for a, b in zip(bd, bn)]),
]:
    def tobytes(b, msb=True):
        out = bytearray()
        for k in range(0, len(b) - 7, 8):
            v = 0
            for j in range(8):
                bit = b[k + j]
                v = (v << 1) | bit if msb else v | (bit << j)
            out.append(v)
        return bytes(out)
    for msb in (True, False):
        bs = tobytes(bl, msb)
        s = sum(1 for x in bs if 32 <= x < 127) / len(bs)
        print(name, msb, round(s, 2), repr(bs[:40]))
