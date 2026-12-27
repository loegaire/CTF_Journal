#!/usr/bin/env python3
"""Play the Dead Air II live scope rounds (Repeater/Crossing/Antenna)."""
import sys, os, time, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import io
from collections import deque
import solve, requests

DIR = os.path.dirname(os.path.abspath(__file__))


def img_from_bytes(b):
    return np.array(Image.open(io.BytesIO(b)).convert('RGB'))


def clusters(mask, minsize=5, conn=2):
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
            comps.append((float(np.mean([p[1] for p in pts])), float(np.mean([p[0] for p in pts])), len(pts)))
    return comps


def wave_state(a):
    yel = ((np.abs(a[:, :, 0].astype(int) - 234) < 30) & (np.abs(a[:, :, 1].astype(int) - 187) < 40) & (np.abs(a[:, :, 2].astype(int) - 99) < 40)).sum()
    return bool(yel > 500)


def green_center(a):
    g = (np.abs(a[:, :, 0].astype(int) - 153) < 25) & (np.abs(a[:, :, 1].astype(int) - 243) < 15) & (np.abs(a[:, :, 2].astype(int) - 202) < 25)
    if g.sum() < 50:
        return None
    cs = clusters(g, 20, 3)
    if not cs:
        return None
    # combine: use the biggest cluster centroid
    cs.sort(key=lambda c: -c[2])
    return (cs[0][0], cs[0][1])


def white_stars(a):
    w = (a[:, :, 0] > 230) & (a[:, :, 1] > 210) & (a[:, :, 2] > 170)
    return [(c[0], c[1]) for c in clusters(w, 10, 2)]


def play_round(session, st, verbose=True, dry_analyze=None):
    """st: state dict with rev, round. Returns (done_json, new_state)."""
    r = session.post(solve.HOST + '/api/move', headers=solve.HEADERS,
                     json={'action': 'track', 'app': 7, 'rev': st['rev'], 'value': ''}, timeout=10, verify=False)
    j = r.json()
    if j.get('result') != 'tracking':
        print("track failed:", str(j)[:300]); return None, j.get('state')
    st = j['state']; rev = st['rev']
    h = dict(solve.HEADERS); h['Accept'] = 'image/png, application/json'
    inp = {'x': -30, 'y': -30, 'down': False}
    target = None; vel = (0.0, 0.0); prev_target = None
    frames = []
    n = 0
    while True:
        r = session.post(solve.HOST + '/api/scope', headers=h,
                         json={'x': inp['x'], 'y': inp['y'], 'down': inp['down'], 'rev': rev},
                         timeout=10, verify=False)
        ct = r.headers.get('content-type', '')
        if not ct.startswith('image/png'):
            j = r.json()
            if verbose:
                print("DONE", {k: v for k, v in j.items() if k != 'state'})
            return j, j.get('state')
        a = img_from_bytes(r.content)
        rem = r.headers.get('x-frame-remaining')
        gc = green_center(a)
        stars = white_stars(a)
        wv = wave_state(a)
        # update target
        if gc is not None:
            newt = gc
            src = 'green'
        else:
            if target is not None:
                px, py = target[0] + vel[0], target[1] + vel[1]
            elif stars:
                px, py = stars[0]
            else:
                px, py = 200, 115
            if stars:
                ds = sorted(stars, key=lambda s: (s[0] - px) ** 2 + (s[1] - py) ** 2)
                d = ((ds[0][0] - px) ** 2 + (ds[0][1] - py) ** 2) ** 0.5
                newt = ds[0] if d < 35 else (px, py)
            else:
                newt = (px, py)
            src = 'track'
        if target is not None:
            vx, vy = newt[0] - target[0], newt[1] - target[1]
            vel = (vx, vy)
        target = newt
        # next input: one step ahead prediction
        nx, ny = target[0] + vel[0], target[1] + vel[1]
        nx = max(0.0, min(400.0, nx)); ny = max(0.0, min(230.0, ny))
        frames.append({'i': n, 'rem': rem, 'wave': wv, 'green': gc, 'nstars': len(stars),
                       'target': (round(target[0], 1), round(target[1], 1)),
                       'pred': (round(nx, 1), round(ny, 1)), 'src': src})
        inp = {'x': round(nx, 1), 'y': round(ny, 1), 'down': wv}
        n += 1


if __name__ == '__main__':
    S = requests.Session()
    r = S.post(solve.HOST + '/api/open', headers=solve.HEADERS, json={}, timeout=10, verify=False)
    st = r.json()['state']
    solve.save('state_latest.json', st)
    print("before: rev", st['rev'], "round", st['round'], "stage", st['stage'], "wrong", st['wrong'], "charge", st['charge'])
    done, nst = play_round(S, st)
    if nst:
        solve.save('state_latest.json', nst)
        print("after: rev", nst['rev'], "round", nst['round'], "stage", nst['stage'], "wrong", nst['wrong'], "charge", nst['charge'])
