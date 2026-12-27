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

def tobytes(bl, msb=True):
    out = bytearray()
    for k in range(0, len(bl) - 7, 8):
        b = 0
        for j in range(8):
            bit = bl[k + j]
            b = (b << 1) | bit if msb else b | (bit << j)
        out.append(b)
    return bytes(out)

pat = b"BYPASS_CTF{"
for msb in (True, False):
    for off in (0,):
        bs = tobytes(bits, msb)
        for i in range(len(bs) - len(pat)):
            ks = bytes(bs[i + k] ^ pat[k] for k in range(len(pat)))
            # check simple: constant, or short period, or small values
            if len(set(ks)) <= 2 or (max(ks) - min(ks) < 8):
                print("simple-key", msb, i, ks)
            # period check
            for per in range(1, 5):
                if all(ks[k] == ks[k % per] for k in range(len(ks))):
                    print("periodic", msb, i, per, ks)
print("done")
