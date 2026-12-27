import sys, json, zlib, struct
from collections import defaultdict
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

def read_bmp(data):
    assert data[:2] == b'BM'
    off = struct.unpack('<I', data[10:14])[0]
    hs = struct.unpack('<I', data[14:18])[0]
    w, h = struct.unpack('<ii', data[18:26])
    bpp = struct.unpack('<H', data[28:30])[0]
    assert bpp == 24, bpp
    topdown = h < 0
    H = abs(h); W = w
    rowbytes = (W*3 + 3)//4*4
    img = [[None]*W for _ in range(H)]
    p = off
    for r in range(H):
        row = data[p:p+rowbytes]
        yy = r if topdown else (H-1-r)
        for cc in range(W):
            b, g, rr = row[cc*3], row[cc*3+1], row[cc*3+2]
            img[yy][cc] = (b, g, rr)
        p += rowbytes
    return W, H, img

def find_triads(W, H, img, fid):
    # positions of exact fiducial colors
    pos = [dict() for _ in range(3)]
    for y in range(H):
        for x in range(W):
            pix = img[y][x]
            for k in range(3):
                if pix == tuple(fid[k]): pos[k][(x,y)] = True
    return pos

def solve_plate(files, prefix, card):
    Wr, Hr, ref = read_bmp(files[f'{prefix}-reference.bmp'])
    We, He, exp = read_bmp(files[f'{prefix}-exposed.bmp'])
    assert (Wr,Hr)==(We,He)
    fid = card['fiducial_bgr']
    # find candidate triads: p0 (fid0), p1 (fid1), p2 (fid2)
    found = []
    pos = [set() for _ in range(3)]
    for y in range(Hr):
        for x in range(Wr):
            pix = ref[y][x]
            for k in range(3):
                if list(pix) == fid[k]: pos[k].add((x,y))
    p0s = sorted(pos[0]); p1s = sorted(pos[1]); p2s = sorted(pos[2])
    triads = []
    for p0 in p0s:
        for p1 in p1s:
            u = (p1[0]-p0[0], p1[1]-p0[1])
            if u == (0,0): continue
            # axis-aligned: u=(d,0) or (0,d)
            if not (u[0]==0 or u[1]==0): continue
            for p2 in p2s:
                v = (p2[0]-p0[0], p2[1]-p0[1])
                if v == (0,0): continue
                if not (v[0]==0 or v[1]==0): continue
                if u[0]*v[0] + u[1]*v[1] != 0: continue
                if abs(u[0])+abs(u[1]) != abs(v[0])+abs(v[1]): continue
                # in bounds for all logical cells 0..15 x 0..15
                ok = True
                for yy in range(16):
                    py = p0[1] + yy*v[1]
                    if py < 0 or py >= Hr: ok = False; break
                    for xx in range(16):
                        px = p0[0] + xx*u[0]
                        if px < 0 or px >= Wr: ok = False; break
                    if not ok: break
                if ok: triads.append((p0, u, v))
    frames = []
    for (p0, u, v) in triads:
        for c in range(3):
            bits = []
            for yy in range(1, 16):
                for xx in range(1, 16):
                    cx = p0[0] + xx*u[0] + yy*v[0]
                    cy = p0[1] + xx*u[1] + yy*v[1]
                    ch = (xx + 2*yy + c) % 3
                    bit = (exp[cy][cx][ch] ^ ref[cy][cx][ch]) & 1
                    bits.append(bit)
            # MSB-first bytes; only first 208 bits needed (26 bytes)
            by = bytearray()
            for i in range(26):
                b = 0
                for k in range(8):
                    b = (b << 1) | bits[i*8+k]
                by.append(b)
            part = by[0]; ln = by[1]; msg = bytes(by[2:22]); crc = struct.unpack('>I', by[22:26])[0]
            if ln == 20 and zlib.crc32(bytes(by[:22])) & 0xffffffff == crc:
                okascii = all(32 <= x < 127 for x in msg)
                frames.append((part, msg, c, p0, u, v, okascii))
    return frames, len(triads)

if __name__ == '__main__':
    byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
    state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
    seqn = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    cs = lib.parse(lib.decrypt(byseq, seqn, '\n'.join(state[str(seqn-1)]).encode(), b'PI'))
    files = cs[0][1]
    card = json.loads(files['plate-card.json'])
    print('card', card)
    for pi in range(4):
        frames, ntr = solve_plate(files, f'plate-{pi}', card)
        print('plate', pi, 'triads', ntr, 'valid frames', len(frames))
        for f in frames:
            print('   part', f[0], 'c', f[2], 'p0', f[3], 'u', f[4], 'v', f[5], 'ascii', f[6], f[1])
