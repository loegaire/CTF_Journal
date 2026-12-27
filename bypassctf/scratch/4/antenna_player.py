#!/usr/bin/env python3
"""Antenna (tuning) live player for Dead Air II."""
import sys, os, time, json, warnings, io
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from collections import deque
import solve, requests

DIR = os.path.dirname(os.path.abspath(__file__))
CENTER = (200.0, 115.0)
BARS = [(22, 85), (95, 158), (168, 231), (241, 304), (314, 377)]


def clusters(mask, minsize=8, conn=2):
    ys, xs = np.nonzero(mask)
    seen = np.zeros_like(mask, bool)
    comps = []
    for y, x in zip(ys, xs):
        if seen[y, x]:
            continue
        q = deque([(y, x)]); seen[y, x] = True; pts = []
        while q:
            cy, cx = q.popleft(); pts.append((cy, cx))
            for dy in range(-conn, conn + 1):
                for dx in range(-conn, conn + 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < mask.shape[0] and 0 <= nx < mask.shape[1] and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True; q.append((ny, nx))
        if len(pts) >= minsize:
            comps.append((float(np.mean([p[1] for p in pts])), float(np.mean([p[0] for p in pts])), len(pts),
                          min(p[1] for p in pts), max(p[1] for p in pts), min(p[0] for p in pts), max(p[0] for p in pts)))
    return comps


def analyze(b):
    a = np.array(Image.open(io.BytesIO(b)).convert('RGB'))
    w = (np.abs(a[:, :, 0].astype(int) - 249) < 12) & (np.abs(a[:, :, 1].astype(int) - 235) < 12) & (np.abs(a[:, :, 2].astype(int) - 203) < 12)
    y = (np.abs(a[:, :, 0].astype(int) - 234) < 20) & (np.abs(a[:, :, 1].astype(int) - 187) < 20) & (np.abs(a[:, :, 2].astype(int) - 99) < 25)
    wc = clusters(w, 25, 2)
    yc = clusters(y, 100, 2)
    cross = None
    if wc:
        wc.sort(key=lambda c: -c[2])
        cross = (wc[0][0], wc[0][1])
    ring = None
    cands = [c for c in yc if (c[4] - c[3]) >= 30 and (c[6] - c[5]) >= 30 and (c[5] + c[6]) / 2 > 20
             and abs((c[4] - c[3]) - (c[6] - c[5])) <= 14]
    if cands:
        cands.sort(key=lambda c: -c[2])
        c = cands[0]
        ring = {'c': (c[0], c[1]), 'n': c[2], 'bbox': (c[3], c[4], c[5], c[6])}
    # bars brightness: mean of (r+g+b) in each bar area
    bars = []
    for (x0, x1) in BARS:
        seg = a[6:11, x0:x1 + 1].reshape(-1, 3).astype(int)
        bars.append(int(seg.sum(axis=1).mean()))
    return cross, ring, bars


D4 = [
    ((1, 0), (0, 1)), ((0, -1), (1, 0)), ((-1, 0), (0, -1)), ((0, 1), (-1, 0)),
    ((-1, 0), (0, 1)), ((1, 0), (0, -1)), ((0, 1), (1, 0)), ((0, -1), (-1, 0)),
]
BOUNDS = (10.0, 390.0, 24.0, 221.5)  # xmin,xmax,ymin,ymax
CAP = 110.0


def clamp_pos(p):
    return (max(BOUNDS[0], min(BOUNDS[1], p[0])), max(BOUNDS[2], min(BOUNDS[3], p[1])))


def matvec(R, v):
    return (R[0][0] * v[0] + R[0][1] * v[1], R[1][0] * v[0] + R[1][1] * v[1])


def play(session, st, verbose=True):
    r = session.post(solve.HOST + '/api/move', headers=solve.HEADERS,
                     json={'action': 'track', 'app': 7, 'rev': st['rev'], 'value': ''}, timeout=10, verify=False)
    j = r.json()
    if j.get('result') != 'tracking':
        print("track failed", str(j)[:200]); return None, j.get('state'), []
    st = j['state']; rev = st['rev']
    h = dict(solve.HEADERS); h['Accept'] = 'image/png, application/json'
    inp = {'x': 200.0, 'y': 115.0, 'down': False}
    log = []; n = 0
    P = {}; cal = {'k': 0.2398, 'R': D4[0]}
    cross_prev = CENTER
    o_last = (0.0, 0.0); down_last = False
    while True:
        r = session.post(solve.HOST + '/api/scope', headers=h,
                         json={'x': inp['x'], 'y': inp['y'], 'down': inp['down'], 'rev': rev},
                         timeout=10, verify=False)
        ct = r.headers.get('content-type', '')
        if not ct.startswith('image/png'):
            j = r.json()
            if verbose:
                print("DONE", {k: v for k, v in j.items() if k != 'state'})
            return j, j.get('state'), log
        t = (36000 - int(r.headers.get('x-frame-remaining'))) / 1000.0
        cross, ring, bars = analyze(r.content)
        if cross is None:
            cross = cross_prev
        else:
            # online mapping update (use displacement produced by the input sent last)
            if down_last and (o_last[0] ** 2 + o_last[1] ** 2) >= 400 and n >= 4:
                d_obs = (cross[0] - cross_prev[0], cross[1] - cross_prev[1])
                if abs(d_obs[0]) + abs(d_obs[1]) > 3:
                    k = cal['k']
                    best = None
                    for R in D4:
                        v = matvec(R, o_last)
                        v = (k * v[0], k * v[1])
                        p_pred = clamp_pos((cross_prev[0] + v[0], cross_prev[1] + v[1]))
                        err = ((p_pred[0] - cross[0]) ** 2 + (p_pred[1] - cross[1]) ** 2) ** 0.5
                        if best is None or err < best[0]:
                            best = (err, R)
                    if best[0] <= 4.0 and best[1] != cal['R']:
                        print(f"  mapping changed at n={n}: err={best[0]:.2f} new R={best[1]}")
                        cal['R'] = best[1]
            cross_prev = cross
        px, py = cross
        phase = 'nav' if n >= 4 else ['calA_set', 'calA_res', 'calB_set', 'calB_res'][n]
        log.append({'n': n, 't': round(t, 3), 'inp': dict(inp), 'cross': (round(px, 1), round(py, 1)),
                    'ring': None if ring is None else (round(ring['c'][0], 1), round(ring['c'][1], 1)),
                    'bars': bars, 'phase': phase, 'R': cal['R']})
        if n == 0:
            P[0] = (px, py)
            inp = {'x': 260.0, 'y': 115.0, 'down': True}
        elif n == 1:
            P[1] = (px, py)
            inp = {'x': 200.0, 'y': 115.0, 'down': False}
        elif n == 2:
            P[2] = (px, py)
            inp = {'x': 200.0, 'y': 65.0, 'down': True}
        elif n == 3:
            P[3] = (px, py)
            dA = (P[1][0] - P[0][0], P[1][1] - P[0][1])
            dB = (P[3][0] - P[2][0], P[3][1] - P[2][1])
            nA = (dA[0] ** 2 + dA[1] ** 2) ** 0.5
            nB = (dB[0] ** 2 + dB[1] ** 2) ** 0.5
            print("calibration dA", dA, "dB", dB, "nA", round(nA, 1), "nB", round(nB, 1))
            if nA > 3 and nB > 3:
                uA = (dA[0] / nA, dA[1] / nA); uB = (-dB[0] / nB, -dB[1] / nB)
                R0 = ((uA[0], uB[0]), (uA[1], uB[1]))
                # snap to nearest D4
                best = None
                for R in D4:
                    e = sum((R[i][j] - R0[i][j]) ** 2 for i in range(2) for j in range(2))
                    if best is None or e < best[0]:
                        best = (e, R)
                cal['R'] = best[1]
                cal['k'] = (nA / 60.0 + nB / 50.0) / 2
            else:
                cal['R'] = D4[0]; cal['k'] = 0.24
            print("R", cal['R'], "k", round(cal['k'], 4))
            inp = {'x': 200.0, 'y': 115.0, 'down': False}
        else:
            if ring is None:
                inp = {'x': 200.0, 'y': 115.0, 'down': False}
            else:
                R = cal['R']; k = cal['k']
                rx, ry = ring['c']
                dx, dy = rx - px, ry - py
                dist = (dx * dx + dy * dy) ** 0.5
                if dist <= 4:
                    inp = {'x': 200.0, 'y': 115.0, 'down': False}
                else:
                    # o = R^T (d/k)
                    ox = (R[0][0] * dx + R[1][0] * dy) / k
                    oy = (R[0][1] * dx + R[1][1] * dy) / k
                    on = (ox * ox + oy * oy) ** 0.5
                    if on > CAP:
                        ox *= CAP / on; oy *= CAP / on
                    inp = {'x': round(CENTER[0] + ox, 1), 'y': round(CENTER[1] + oy, 1), 'down': True}
        # store the effective input sent for next frame
        if inp['down']:
            ox, oy = inp['x'] - CENTER[0], inp['y'] - CENTER[1]
            on = (ox * ox + oy * oy) ** 0.5
            if on > CAP:
                ox *= CAP / on; oy *= CAP / on
            o_last = (ox, oy); down_last = True
        else:
            o_last = (0.0, 0.0); down_last = False
        n += 1


if __name__ == '__main__':
    S = requests.Session()
    r = S.post(solve.HOST + '/api/open', headers=solve.HEADERS, json={}, timeout=10, verify=False)
    st = r.json()['state']; solve.save('state_latest.json', st)
    print("before: rev", st['rev'], "round", st['round'], "wrong", st['wrong'])
    done, nst, log = play(S, st)
    json.dump(log, open('antenna_log.json', 'w'))
    if nst:
        solve.save('state_latest.json', nst)
        print("after: rev", nst['rev'], "round", nst['round'], "wrong", nst['wrong'])
    for e in log[:12]:
        print(e)
    print("...")
    for e in log[-10:]:
        print(e)
