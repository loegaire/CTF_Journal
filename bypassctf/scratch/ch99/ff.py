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
pos = [i for i, x in enumerate(bs) if x == 0xFF]
print("ff positions", pos)
print("diffs", [pos[i+1] - pos[i] for i in range(len(pos) - 1)])
pos0 = [i for i, x in enumerate(bs) if x == 0x00]
print("00 positions", pos0)
# count runs of 8 ones in the bit stream
s = ''.join(map(str, bits))
import re
ms = [m.start() for m in re.finditer('11111111', s)]
print("bit-level 11111111 at", ms[:40], "count", len(ms))
print("diffs", [ms[i+1] - ms[i] for i in range(len(ms) - 1)][:40])
