import json

n = json.load(open('/home/thinh/ctf/bypassctf/scratch/ch52_note19.json'))
g = n["evidence"][0]["json"]
frames = g["frames"]
x0, y0 = g["anchored_position"]
vlo, vhi = g["velocity_bounds"]
alo, ahi = g["acceleration_bounds"]
print("ticks:", [f["tick"] for f in frames], "points per frame:", [len(f["points"]) for f in frames])
sets = [(f["tick"], set(map(tuple, f["points"]))) for f in frames]
sols = []
for vx in range(vlo, vhi + 1):
    for vy in range(vlo, vhi + 1):
        for ax in range(alo, ahi + 1):
            for ay in range(alo, ahi + 1):
                ok = True
                for t, S in sets:
                    px = x0 + vx * t + ax * t * (t - 1) // 2
                    py = y0 + vy * t + ay * t * (t - 1) // 2
                    if (px, py) not in S:
                        ok = False; break
                if ok:
                    sols.append((vx, vy, ax, ay))
                    print("SOL:", vx, vy, ax, ay)
print("n sols", len(sols))
if len(sols) == 1:
    vx, vy, ax, ay = sols[0]
    pts = []
    for t, S in sets:
        px = x0 + vx * t + ax * t * (t - 1) // 2
        py = y0 + vy * t + ay * t * (t - 1) // 2
        pts.append(f"{px},{py}")
    ans = f"{x0},{y0},{vx},{vy},{ax},{ay}|" + ";".join(pts)
    print("ANSWER:", ans)
    open('/home/thinh/ctf/bypassctf/scratch/ch52_n19_answer.txt', 'w').write(ans)
