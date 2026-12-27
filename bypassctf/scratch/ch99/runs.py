p = '/home/thinh/ctf/bypassctf/artifacts/ch99/x/handout/capture.vcd'
t = 0
events = []
for line in open(p):
    line = line.strip()
    if line.startswith('#'):
        t = int(line[1:])
    elif line in ('1d', '0d'):
        events.append((t, int(line[0])))
# runs in time units of B
B = 42633015
runs = []
for i in range(len(events) - 1):
    d = (events[i+1][0] - events[i][0]) / B
    runs.append((round(d), events[i][1]))
from collections import Counter
print(Counter(r[0] for r in runs).most_common(20))
# print runs >= 8
big = [(k, r) for k, r in enumerate(runs) if r[0] >= 8]
print("num runs>=8:", len(big), big[:30])
# show positions in bits
pos = 0
for k, (ln, val) in enumerate(runs):
    if ln >= 8:
        print("run", k, "pos", pos, "len", ln, "val", val)
    pos += ln
