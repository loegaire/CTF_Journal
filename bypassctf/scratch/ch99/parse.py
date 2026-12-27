import re
from collections import Counter

p = '/home/thinh/ctf/bypassctf/artifacts/ch99/x/handout/capture.vcd'
events = []
t = 0
cur = {'d': 0, 'n': 0}
data_events = []
for line in open(p):
    line = line.strip()
    if line.startswith('#'):
        t = int(line[1:])
    elif line in ('1d', '0d'):
        cur['d'] = int(line[0])
        data_events.append((t, cur['d']))
    elif line in ('1n', '0n'):
        cur['n'] = int(line[0])
print("data transitions:", len(data_events))
print("first 10:", data_events[:10])
print("last 5:", data_events[-5:])
# durations between transitions
durs = [data_events[i+1][0] - data_events[i][0] for i in range(len(data_events)-1)]
print("min dur", min(durs), "max", max(durs))
c = Counter(durs)
print("most common durations:", c.most_common(15))
# total span
print("span", data_events[-1][0] - data_events[0][0])
