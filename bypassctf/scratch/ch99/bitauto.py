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
n = len(bits)
print("nbits", n)
res = []
for lag in range(1, 260):
    eq = sum(1 for i in range(n - lag) if bits[i] == bits[i + lag])
    res.append((eq / (n - lag), lag))
res.sort(reverse=True)
print("top lags:", [(round(r, 3), l) for r, l in res[:15]])
