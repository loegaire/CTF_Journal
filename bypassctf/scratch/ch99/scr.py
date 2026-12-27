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
bs = bytearray()
for k in range(0, len(bits) - 7, 8):
    v = 0
    for j in range(8):
        v = (v << 1) | bits[k + j]
    bs.append(v)

def score(b):
    return sum(1 for x in b if 32 <= x < 127) / len(b)

def show(name, b):
    sc = score(b)
    s = bytes(b).decode('latin1')
    if sc > 0.85:
        print("HIT", name, round(sc, 2), repr(s[:80]))
    return sc, s

best = []
# single-byte xor
for k in range(256):
    b = bytes(x ^ k for x in bs)
    sc, s = show(f"xor{k}", b)
    best.append((sc, f"xor{k}", s[:60]))
# add/sub constant
for k in range(256):
    b = bytes((x + k) & 255 for x in bs)
    sc, s = show(f"add{k}", b)
    best.append((sc, f"add{k}", s[:60]))
# index xor
for name, fn in [
    ("idx", lambda x, i: x ^ (i & 255)),
    ("idx+1", lambda x, i: x ^ ((i + 1) & 255)),
    ("idx mod 16", lambda x, i: x ^ (i % 16)),
    ("nibble_swap", lambda x, i: ((x << 4) | (x >> 4)) & 255),
    ("bitrev", lambda x, i: int(f"{x:08b}"[::-1], 2)),
    ("not", lambda x, i: x ^ 255),
]:
    b = bytes(fn(x, i) for i, x in enumerate(bs))
    sc, s = show(name, b)
    best.append((sc, name, s[:60]))
best.sort(reverse=True)
for sc, name, s in best[:10]:
    print(round(sc, 2), name, repr(s))
