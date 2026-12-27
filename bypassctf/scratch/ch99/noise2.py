p = '/home/thinh/ctf/bypassctf/artifacts/ch99/x/handout/capture.vcd'
t = 0
evn = []
evd = []
for line in open(p):
    line = line.strip()
    if line.startswith('#'):
        t = int(line[1:])
    elif line in ('1n', '0n'):
        evn.append((t, int(line[0])))
    elif line in ('1d', '0d'):
        evd.append((t, int(line[0])))
print("noise events", len(evn), "start", evn[0], "end", evn[-1])
durs = [evn[i+1][0] - evn[i][0] for i in range(len(evn) - 1)]
import statistics
print("noise dur min", min(durs), "max", max(durs), "mean", round(statistics.mean(durs)))
print("noise rate", round(len(durs) / ((evn[-1][0] - evn[0][0]) / 1e12), 1), "Hz")
# is noise durations per-value quantized? print histogram buckets
from collections import Counter
c = Counter(d // 1000000 for d in durs)
print("top buckets (ms):", c.most_common(10))
# check whether noise edges align with data bit boundaries
B = 42633015
print("noise edges mod B:", Counter(e[0] % B for e in evn[:20]).most_common(5))
# check noise as OOK: are noise transitions regular (e.g. periodic)?
d_sorted = sorted(durs)
print("percentiles", [d_sorted[int(len(d_sorted) * q)] for q in (0.1, 0.25, 0.5, 0.75, 0.9)])
