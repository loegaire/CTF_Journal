import re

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

def to_str(bitlist, n, msb):
    out = []
    for k in range(0, len(bitlist) - n + 1, n):
        v = 0
        for j in range(n):
            bit = bitlist[k + j]
            v = (v << 1) | bit if msb else v | (bit << j)
        out.append(v)
    return out

for n in range(5, 13):
    for msb in (True, False):
        vals = to_str(bits, n, msb)
        for inv in (False, True):
            s = ''.join(chr(v if not inv else (v ^ ((1 << n) - 1))) for v in vals)
            printable = sum(1 for c in s if 32 <= ord(c) < 127) / max(1, len(s))
            if printable > 0.85 or 'BYPASS' in s or 'ctf' in s.lower():
                print("HIT", n, msb, inv, round(printable, 2), repr(s[:80]))
# also try starting at different bit offsets
best = []
for off in range(0, 16):
    for n in (7, 8, 9, 10):
        for msb in (True, False):
            vals = to_str(bits[off:], n, msb)
            s = ''.join(chr(v) if 32 <= v < 127 else '.' for v in vals)
            score = s.count('.')
            best.append((score, off, n, msb, s[:60]))
best.sort()
for score, off, n, msb, s in best[:10]:
    print(score, off, n, msb, s)
