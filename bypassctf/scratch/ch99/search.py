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

def score(b):
    return sum(1 for x in b if 32 <= x < 127) / max(1, len(b))

hits = []
for off in range(0, 16):
    for inv in (False, True):
        for msb in (True, False):
            bl = bits[off:]
            if inv:
                bl = [1 - x for x in bl]
            for revbl in (False, True):
                b2 = list(bl)
                if revbl:
                    b2 = b2[::-1]
                bs = tobytes(b2, msb)
                # xor constants
                for k in [0, 0x55, 0xAA, 0xFF]:
                    bb = bytes(x ^ k for x in bs)
                    s = score(bb)
                    if s > 0.85:
                        hits.append((s, off, inv, msb, revbl, k, bb[:60]))
print("hits:", len(hits))
for h in hits[:10]:
    print(h)
# try reading 8-bit groups with interleaving k streams
best = []
for K in range(2, 17):
    for msb in (True, False):
        # deinterleave: stream split into K streams
        de = []
        for r in range(K):
            de += bits[r::K]
        bs = tobytes(de, msb)
        best.append((score(bs), K, msb, bs[:40]))
best.sort(reverse=True)
for s, K, msb, bs in best[:5]:
    print("interleave", round(s, 2), K, msb, bs[:40])
