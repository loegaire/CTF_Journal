import json

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note2.json'))
g = n["evidence"][0]["json"]
imp = g["impulses"]
x0, v0, d, fv, k, gain, bias = -25, -19, 17, 119, -1, 3, -417
T = len(imp)
xs = []
x, v = x0, v0
for t in range(T):
    v = v + imp[t] - (x // d)
    x = x + v
    xs.append(x)
print("final x", x, "final v", v)
bad = []
for r in g["readings"]:
    t = r["tick"]; pt = t + k
    exp = gain * xs[pt] + bias
    if exp != r["sensor"]:
        bad.append((t, r["sensor"], exp))
bad.sort()
print("bad:", bad)
ticks = sorted(b[0] for b in bad)
ans = f"{x0},{v0},{d},{fv},{k},{gain},{bias}|" + ",".join(str(t) for t in ticks)
print("ANSWER:", ans)
open('/home/thinh/ctf/bypassctf/scratch/ch52_n2_answer.txt', 'w').write(ans)
