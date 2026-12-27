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
bs = bytes(bs)
n = len(bs)

def sc(b):
    return sum(1 for x in b if 32 <= x < 127) / max(1, len(b))

# whole-stream matrix transposition: rows r, cols c
for r in range(2, 60):
    if n % r: continue
    c = n // r
    # fill row-major, read column-major
    t1 = bytes(bs[i * c + j] for j in range(c) for i in range(r))
    t2 = bytes(bs[j * r + i] for i in range(r) for j in range(c))
    for name, t in (("col", t1), ("row", t2)):
        s = sc(t)
        if s > 0.8:
            print("HIT", r, c, name, round(s, 2), repr(t[:50]))
print("done whole")
# per packet transposition sizes 16 (4x4), 8 (2x4), 24, 32
for N, r, c in [(16, 4, 4), (8, 2, 4), (12, 3, 4), (20, 4, 5), (24, 4, 6), (32, 4, 8), (9, 3, 3), (15, 3, 5), (21, 3, 7), (28, 4, 7), (35, 5, 7)]:
    if n % N: continue
    out = []
    for k in range(0, n, N):
        ch = bs[k:k + N]
        out += [ch[i * c + j] for j in range(c) for i in range(r)]
    s = sc(out)
    if s > 0.8:
        print("HIT packet", N, r, c, round(s, 2), repr(bytes(out[:50])))
print("done packet")
