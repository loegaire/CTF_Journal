#!/usr/bin/env python3
"""Page 18: PPM calibration film, 4-bit symbols in R channel, cyclic row shifts, archive reconstruction."""
import json, os, base64, hashlib, struct

HERE = os.path.dirname(os.path.abspath(__file__))

def parse_ppm(data):
    # P6 header: magic, width height, maxval, then binary RGB
    # tokenize header skipping comments
    idx = 0
    toks = []
    while len(toks) < 4:
        while data[idx:idx+1].isspace(): idx += 1
        if data[idx:idx+1] == b'#':
            while data[idx:idx+1] != b'\n': idx += 1
            continue
        start = idx
        while not data[idx:idx+1].isspace(): idx += 1
        toks.append(data[start:idx])
    magic = toks[0]; W = int(toks[1]); H = int(toks[2]); maxv = int(toks[3])
    idx += 1  # single whitespace after maxval
    assert magic == b'P6' and maxv == 255
    pix = data[idx:idx + W*H*3]
    return W, H, pix

def main():
    p = json.load(open(os.path.join(HERE, 'page18.json')))
    ev = {e['name']: e for e in p['evidence']}
    card = ev['card.json']['json']
    ppm = base64.b64decode(ev['film.ppm']['base64'])
    W, H, pix = parse_ppm(ppm)
    print('PPM', W, H, 'pix bytes', len(pix), 'expected', W*H*3, 'shifts', card['row_left_shifts'])
    assert (W, H) == (card['width'], card['height']) and len(pix) == W*H*3
    # prototypes from calibration: middle sample (samples are v, v+1, v+2 -> prototype v+1)
    proto = {}
    for c in card['calibration']:
        s = c['samples']
        proto[c['nibble']] = sum(s)/len(s)  # center
    protos = [(v, nib) for nib, v in proto.items()]
    print('prototypes:', sorted(protos))
    # check distinctness and gap
    vals = sorted(v for v, _ in protos)
    print('min gap', min(vals[i+1]-vals[i] for i in range(len(vals)-1)))
    # extract rows and undo shifts
    rows = []
    for r in range(H):
        row = [pix[(r*W + x)*3] for x in range(W)]  # red channel
        shift = card['row_left_shifts'][r]
        # row was shifted left by shift: out[x] = orig[(x+shift)%W] -> orig[k] = out[(k-shift)%W]
        undo = [row[(k - shift) % W] for k in range(W)]
        rows.append(undo)
    # read symbols row-major
    syms = []
    for row in rows:
        syms.extend(row)
    print('n symbols', len(syms), 'bytes', len(syms)//2)
    nibs = []
    for v in syms:
        nib = min(protos, key=lambda t: abs(t[0]-v))[1]
        nibs.append(nib)
    data = bytes((nibs[i] << 4) | nibs[i+1] for i in range(0, len(nibs)-1, 2))
    size = card['size']
    arc = data[:size]
    print('decoded bytes', len(data), 'tail after size nonzero?', any(data[size:]))
    h = hashlib.sha256(arc).hexdigest()
    print('sha256', h, 'expected', card['archive_sha256'], 'match', h == card['archive_sha256'])
    if h == card['archive_sha256']:
        ans = arc[256:256+48].decode('ascii')
        print('ANSWER:', ans)
        json.dump({'answer': ans}, open(os.path.join(HERE, 'page18_answer.json'), 'w'), indent=1)
        open(os.path.join(HERE, 'page18_archive.bin'), 'wb').write(arc)

if __name__ == '__main__':
    main()
