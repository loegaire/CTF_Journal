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
s = ''.join(map(str, bits))
from collections import Counter
for w in (6, 7, 8, 9, 10, 12):
    c = Counter(s[i:i + w] for i in range(len(s) - w + 1))
    top = c.most_common(5)
    print(w, [(k, v) for k, v in top])
# positions of the top 9-bit pattern
w = 9
c = Counter(s[i:i + w] for i in range(len(s) - w + 1))
pat, cnt = c.most_common(1)[0]
pos = [i for i in range(len(s) - w + 1) if s[i:i + w] == pat]
print("pat", pat, cnt, "positions", pos[:30])
import numpy as np
print("diffs", np.diff(pos)[:30].tolist() if len(pos) > 1 else None)
