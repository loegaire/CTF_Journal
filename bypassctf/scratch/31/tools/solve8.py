import sys, json, struct, zlib, hashlib
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/31/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/scratch/31/data/archive.bin')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/31/state.json'))
cs = lib.parse(lib.decrypt(byseq, 8, '\n'.join(state['7']).encode(), b'BA'))

# ---------- record 0: Trajectory Forge ----------
tr = json.loads(cs[0][1]['tracks.json'])
frames = tr['frames']; x0, y0 = tr['anchored_position']; vb = tr['velocity_bounds']; ab = tr['acceleration_bounds']
pts = {f['tick']: set(map(tuple, f['points'])) for f in frames}
ticks = [f['tick'] for f in frames]
print('nticks', len(ticks), 'ticks', ticks, 'anchored', (x0, y0), 'vb', vb, 'ab', ab, 'genuine', tr.get('genuine_detections'))
sols = []
for vx in range(vb[0], vb[1]+1):
    for vy in range(vb[0], vb[1]+1):
        for ax in range(ab[0], ab[1]+1):
            for ay in range(ab[0], ab[1]+1):
                ok = True
                for t in ticks:
                    x = x0 + vx*t + ax*t*(t-1)//2; y = y0 + vy*t + ay*t*(t-1)//2
                    if (x, y) not in pts[t]: ok = False; break
                if ok: sols.append((vx, vy, ax, ay))
print('solutions', sols)
assert len(sols) == 1
vx, vy, ax, ay = sols[0]
coords = [f"{x0 + vx*t + ax*t*(t-1)//2},{y0 + vy*t + ay*t*(t-1)//2}" for t in ticks]
ans0 = f"{x0},{y0},{vx},{vy},{ax},{ay}|" + ';'.join(coords)
print('ans0:', ans0)

# ---------- record 1: Erased Stripes ----------
card = json.loads(cs[1][1]['card.json'])
print('card', card)
B = card['block_bytes']; lanes = {}; stripe_seen = {}
for k, v in cs[1][1].items():
    if not k.startswith('shards/'): continue
    stripe = struct.unpack('>H', v[0:2])[0]; lane = v[2]; block = v[3:3+B]; crc = struct.unpack('>I', v[3+B:3+B+4])[0]
    ok = (zlib.crc32(v[:3+B]) & 0xffffffff) == crc
    print(k, 'stripe', stripe, 'lane', lane, 'crc ok', ok)
    lanes[(stripe, lane)] = block
# reconstruct lane 5 = lane6 XOR lanes 0..4
stripe = 0
xor_lane = lanes[(stripe, 6)]
rec = bytearray(xor_lane)
for l in range(5):
    blk = lanes[(stripe, l)]
    for i in range(B): rec[i] ^= blk[i]
lanes[(stripe, 5)] = bytes(rec)
stream = b''.join(lanes[(stripe, l)] for l in range(6))
print('concat len', len(stream), 'size', card['size'])
# remove zero padding
stream = stream[:card['size']] if len(stream) >= card['size'] else stream.rstrip(b'\x00')
print('trimmed len', len(stream), 'sha', hashlib.sha256(stream).hexdigest(), 'target', card['archive_sha256'], hashlib.sha256(stream).hexdigest() == card['archive_sha256'])
if hashlib.sha256(stream).hexdigest() != card['archive_sha256']:
    # try rstrip zeros first
    s2 = b''.join(lanes[(stripe, l)] for l in range(6)).rstrip(b'\x00')
    print('rstrip len', len(s2), 'sha', hashlib.sha256(s2).hexdigest() == card['archive_sha256'])
    stream = s2
ans1 = stream[256:256+48].decode('ascii', errors='replace')
print('ans1:', ans1)
if len(stream) == card['size'] and hashlib.sha256(stream).hexdigest() == card['archive_sha256']:
    state['8'] = [ans0, ans1]
    json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/31/state.json', 'w'))
    try:
        c2 = lib.parse(lib.decrypt(byseq, 9, '\n'.join(state['8']).encode(), b'BA'))
        print('SEQ9 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
    except Exception as e:
        print('seq9 FAIL', repr(e))
