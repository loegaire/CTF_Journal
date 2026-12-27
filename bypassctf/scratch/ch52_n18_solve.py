import json, zlib

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note18.json'))
ev = {e["name"]: e["json"] for e in n["evidence"]}
ring = ev["shuffled-ring.json"]
hist = ring["history_oldest_first"]
samples = ring["samples"]
crc_want = ring["message_crc32"]
model = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_n18_model.json'))
coef = model["coef"]; bias = model["bias"]
print("n samples", len(samples), "hist", hist, "crc", crc_want)

def decode(r):
    y = [samples[(t + r) % len(samples)] for t in range(len(samples))]
    # x[-8..-1] = hist (oldest first)
    x = list(hist)
    msg = []
    for t in range(len(samples)):
        val = y[t] - bias - sum(coef[i] * x[len(x) - i] for i in range(1, 9))
        x.append(val)
        msg.append(val)
    return msg

found = []
for r in range(len(samples)):
    msg = decode(r)
    if all(32 <= v < 127 for v in msg):
        bs = bytes(msg)
        c = zlib.crc32(bs) & 0xFFFFFFFF
        print("rot", r, "crc", c, "match", c == crc_want, "msg:", bs[:80])
        if c == crc_want:
            found.append((r, bs))
print("found", len(found))
if found:
    r, bs = found[0]
    print("rotation", r, "len", len(bs))
    print(bs.decode())
    print(repr(bs))
    ans = bs.decode() + "|" + ",".join(map(str, coef)) + "," + str(bias)
    open('/home/thinh/ctf/bypassctf/scratch/ch52_n18_answer.txt', 'w').write(ans)
    print("ANSWER:", ans)
