import sys, json, zlib
from fractions import Fraction
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs = lib.parse(lib.decrypt(byseq, 43, '\n'.join(state['42']).encode(), b'PI'))

# ---------- record 0: Fractional Press ----------
pr = json.loads(cs[0][1]['press.json'])
alpha = pr['alphabet']; weights = pr['weights']; length = pr['length']
tag = Fraction(int(pr['tag_hex'], 16), 1 << pr['denominator_power'])
TW = sum(weights)
cum = [0]
for w in weights: cum.append(cum[-1] + w)
lo = Fraction(0); hi = Fraction(1)
out = []
for step in range(length):
    span = hi - lo
    # find symbol
    for i in range(len(alpha)):
        l2 = lo + span * cum[i] / TW
        h2 = lo + span * cum[i+1] / TW
        if l2 <= tag < h2:
            out.append(alpha[i]); lo, hi = l2, h2; break
    else:
        print('decode fail at', step); break
msg = ''.join(out)
print('msg:', msg, 'len', len(msg))
print('crc32', zlib.crc32(msg.encode()) & 0xffffffff, 'given', pr['crc32'])
ans0 = msg

# ---------- record 1: Trajectory Forge ----------
tr = json.loads(cs[1][1]['tracks.json'])
frames = tr['frames']; ax0, ay0 = tr['anchored_position']
vb = tr['velocity_bounds']; ab = tr['acceleration_bounds']
pts = {f['tick']: set(map(tuple, f['points'])) for f in frames}
ticks = [f['tick'] for f in frames]
sols = []
for vx in range(vb[0], vb[1]+1):
    for vy in range(vb[0], vb[1]+1):
        for ax in range(ab[0], ab[1]+1):
            for ay in range(ab[0], ab[1]+1):
                ok = True
                for t in ticks:
                    x = ax0 + vx*t + ax*t*(t-1)//2
                    y = ay0 + vy*t + ay*t*(t-1)//2
                    if (x, y) not in pts[t]: ok = False; break
                if ok: sols.append((vx, vy, ax, ay))
print('trajectory solutions', sols)
assert len(sols) == 1
vx, vy, ax, ay = sols[0]
coords = []
for t in ticks:
    x = ax0 + vx*t + ax*t*(t-1)//2
    y = ay0 + vy*t + ay*t*(t-1)//2
    coords.append(f"{x},{y}")
ans1 = f"{ax0},{ay0},{vx},{vy},{ax},{ay}|" + ';'.join(coords)
print('ans1:', ans1)
state['43'] = [ans0, ans1]
json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/16/state.json', 'w'))
try:
    c2 = lib.parse(lib.decrypt(byseq, 44, '\n'.join(state['43']).encode(), b'PI'))
    print('SEQ44 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
except Exception as e:
    print('seq44 FAIL', repr(e))
