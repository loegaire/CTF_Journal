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
runs = []
for i in range(len(events) - 1):
    runs.append((round((events[i+1][0] - events[i][0]) / B), events[i][1]))
from collections import Counter
c1 = Counter(r[0] for r in runs if r[1] == 1)
c0 = Counter(r[0] for r in runs if r[1] == 0)
print("runs of 1:", sorted(c1.items()))
print("runs of 0:", sorted(c0.items()))
print("max1", max(c1), "max0", max(c0))
# total bits by value
print("bits 1:", sum(k*v for k, v in c1.items()), "bits 0:", sum(k*v for k, v in c0.items()))
