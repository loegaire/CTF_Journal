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
bs = [0] * (len(bits) // 8)
for k in range(0, len(bs) * 8, 8):
    v = 0
    for j in range(8):
        v = (v << 1) | bits[k + j]
    bs[k // 8] = v

def sc(b):
    return sum(1 for x in b if 32 <= x < 127) / max(1, len(b))

hits = []
for N in range(2, 41):
    for op in ('rev', 'rot1', 'sortasc'):
        out = []
        for i in range(0, len(bs), N):
            ch = bs[i:i + N]
            if op == 'rev':
                out += ch[::-1]
            elif op == 'rot1':
                out += ch[1:] + ch[:1]
            else:
                out += sorted(ch)
        s = sc(out)
        if s > 0.8:
            hits.append((s, N, op, bytes(out)[:40]))
print("hits:", hits[:10])
# also try byte-level bit-reverse per packet with rev order
for N in (2, 4, 8, 16):
    out = []
    for i in range(0, len(bs), N):
        ch = bs[i:i + N][::-1]
        for x in ch:
            out.append(int(f"{x:08b}"[::-1], 2))
    print(N, round(sc(out), 2), bytes(out[:30]))
