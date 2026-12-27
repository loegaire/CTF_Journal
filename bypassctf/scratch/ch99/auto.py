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
print("bytes", len(bs))
# autocorrelation at various lags
for lag in range(1, 60):
    eq = sum(1 for i in range(len(bs) - lag) if bs[i] == bs[i + lag])
    print(lag, round(eq / (len(bs) - lag), 3))
