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
end = events[-1][0]
H = 2 * B

def level(tt):
    idx = 0
    for k, (et, ev) in enumerate(events):
        if et <= tt:
            idx = k
        else:
            break
    return events[idx][1]

nH = (end - start) // H
bits = []
invalid = 0
for k in range(nH):
    t0 = start + k * H
    a = level(t0 + B // 2)
    b = level(t0 + B + B // 2)
    if a == 1 and b == 0:
        bits.append(1)
    elif a == 0 and b == 1:
        bits.append(0)
    else:
        invalid += 1
        bits.append(None)
print("half-bits", nH, "invalid", invalid)
bl = [x for x in bits if x is not None]
print("bits", len(bl))
print(''.join(str(x) for x in bl[:120]))
def tobytes(b, msb=True):
    out = bytearray()
    for k in range(0, len(b) - 7, 8):
        v = 0
        for j in range(8):
            bit = b[k + j]
            v = (v << 1) | bit if msb else v | (bit << j)
        out.append(v)
    return bytes(out)
for msb in (True, False):
    print(msb, repr(tobytes(bl, msb)[:50]))
