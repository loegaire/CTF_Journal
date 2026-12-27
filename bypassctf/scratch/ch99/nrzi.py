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
# transitions set
trans = set(e[0] for e in events)
bits_nrzi = []
for k in range(nbits):
    ts = start + k * B
    bits_nrzi.append(1 if ts in trans else 0)
def tobytes(b, msb=True):
    out = bytearray()
    for k in range(0, len(b) - 7, 8):
        v = 0
        for j in range(8):
            bit = b[k + j]
            v = (v << 1) | bit if msb else v | (bit << j)
        out.append(v)
    return bytes(out)
for inv in (False, True):
    bl = [1 - x for x in bits_nrzi] if inv else bits_nrzi
    for msb in (True, False):
        bs = tobytes(bl, msb)
        sc = sum(1 for x in bs if 32 <= x < 127) / len(bs)
        print(inv, msb, round(sc, 2), repr(bs[:40]))
