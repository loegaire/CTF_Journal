#!/usr/bin/env python3
"""Crossing v2: stage-before-column, wait for gap alignment, then cross."""
import sys, os, time, json, warnings, io
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from collections import deque
import solve, requests

DIR = os.path.dirname(os.path.abspath(__file__))
V = 93.0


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


def parse_frame(b):
    a = np.array(Image.open(io.BytesIO(b)).convert('RGB'))
    wmask = (a[:, :, 0] > 220) & (a[:, :, 1] > 220) & (a[:, :, 2] > 200)
    player = None
    for c in clusters(wmask, 25, 2):
        if c[2] >= 30 and c[0] < 360:
            player = (c[0], c[1]); break
    omask = (np.abs(a[:, :, 0].astype(int) - 247) < 25) & (np.abs(a[:, :, 1].astype(int) - 167) < 30) & (np.abs(a[:, :, 2].astype(int) - 125) < 30)
    colsum = omask.sum(axis=0)
    xs = [x for x in range(400) if colsum[x] > 20]
    cols = []
    if xs:
        start = prev = xs[0]
        for x in xs[1:]:
            if x - prev <= 2:
                prev = x
            else:
                cols.append((start, prev)); start = prev = x
        cols.append((start, prev))
    out_cols = []
    for (x0, x1) in cols:
        if x1 - x0 < 5 or x1 - x0 > 25:
            continue
        xc = (x0 + x1) // 2
        col = omask[:, max(0, xc - 2):xc + 3].any(axis=1)
        runs = []; start = None
        for y in range(230):
            if not col[y] and start is None:
                start = y
            if col[y] and start is not None:
                runs.append((start, y - 1)); start = None
        if start is not None:
            runs.append((start, 229))
        runs = [r for r in runs if r[1] - r[0] >= 10]
        gap = max(runs, key=lambda r: r[1] - r[0]) if runs else None
        out_cols.append({'x0': x0, 'x1': x1, 'xc': xc, 'gap': gap,
                         'gc': (gap[0] + gap[1]) / 2 if gap else None,
                         'gh': gap[1] - gap[0] if gap else None})
    return player, out_cols


def fit_model(samples):
    if len(samples) < 8:
        return None
    t = np.array([s[0] for s in samples]); c = np.array([s[1] for s in samples])
    best = None
    for T in np.arange(2.5, 14.0, 0.05):
        w = 2 * np.pi / T
        X = np.c_[np.sin(w * t), np.cos(w * t), np.ones(len(t))]
        coef, _, _, _ = np.linalg.lstsq(X, c, rcond=None)
        rms = float(np.sqrt(((X @ coef - c) ** 2).mean()))
        if best is None or rms < best[0]:
            best = (rms, T, coef)
    rms, T, coef = best
    w = 2 * np.pi / T
    amp = float(np.hypot(coef[0], coef[1]))
    return {'T': float(T), 'A': float(coef[0]), 'B': float(coef[1]), 'C': float(coef[2]), 'rms': rms,
            'amp': amp, 'n': len(samples),
            'fn': (lambda tt, coef=coef, w=w: float(coef[2] + coef[0] * np.sin(w * tt) + coef[1] * np.cos(w * tt)))}


def play(session, st, wait_t=5.5, verbose=True, save_dir=None):
    r = session.post(solve.HOST + '/api/move', headers=solve.HEADERS,
                     json={'action': 'track', 'app': 7, 'rev': st['rev'], 'value': ''}, timeout=10, verify=False)
    j = r.json()
    if j.get('result') != 'tracking':
        print("track failed", str(j)[:200]); return None, j.get('state'), []
    st = j['state']; rev = st['rev']
    h = dict(solve.HEADERS); h['Accept'] = 'image/png, application/json'
    inp = {'x': 0, 'y': 115, 'down': False}
    log = []; samples = {}; xc_keys = []; models = {}; halfh = {}; stage_y_choice = {}
    cross_xc = None
    last_player = (19.0, 115.0); n = 0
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
        player, cols = parse_frame(r.content)
        if player: last_player = player
        if cross_xc is not None and last_player[0] >= cross_xc + 6:
            cross_xc = None
        for c in cols:
            xc = c['xc']
            if xc not in samples:
                samples[xc] = []; xc_keys.append(xc)
            if c['gc'] is not None:
                samples[xc].append((t, c['gc']))
                if c['gh'] is not None:
                    halfh.setdefault(xc, []).append(c['gh'] / 2)
        cols_sorted = sorted(cols, key=lambda c: c['xc'])
        if t >= wait_t:
            for xc in xc_keys:
                if xc not in models:
                    m = fit_model(samples[xc])
                    if m: models[xc] = m
        px, py = last_player
        action = 'wait'
        if save_dir:
            open(os.path.join(save_dir, f'f{n:03d}.png'), 'wb').write(r.content)
        if t >= wait_t and models:
            nxt = None
            for c in cols_sorted:
                if c['xc'] + 4 > px:
                    nxt = c; break
            if nxt is None:
                inp = {'x': 395, 'y': 115, 'down': True}; action = 'exit'
            else:
                xc = nxt['xc']; x0 = nxt['x0']; x1 = nxt['x1']
                m = models.get(xc)
                if m is None:
                    inp = {'x': 395, 'y': 115, 'down': False}; action = 'nomodel'
                else:
                    hh = float(np.median(halfh[xc])) if xc in halfh and halfh[xc] else 30.0
                    margin = max(4.0, hh - 6.0 - 4.5)
                    stage_x = x0 - 16.0
                    yhi = m['C'] + m['amp']; ylo = m['C'] - m['amp']
                    cans = [yy for yy in (yhi, ylo) if 2 <= yy <= 228] or [m['C']]
                    if xc not in stage_y_choice:
                        stage_y_choice[xc] = min(cans, key=lambda yy: abs(yy - py))
                    stage_y = stage_y_choice[xc]
                    if cross_xc == xc or (cross_xc is None and px >= stage_x - 14 and px <= xc + 4 and
                                          abs(m['fn'](t) - py) <= margin and abs(m['fn'](t + 0.30) - py) <= margin):
                        if cross_xc is None:
                            cross_xc = xc
                        ty = m['fn'](t + 0.18)
                        inp = {'x': round(x1 + 16, 1), 'y': round(ty, 1), 'down': True}
                        action = f'cross{xc}'
                    elif px < stage_x - 14:
                        inp = {'x': round(stage_x, 1), 'y': round(stage_y, 1), 'down': True}
                        action = f'toStage{xc}'
                    else:
                        inp = {'x': round(stage_x, 1), 'y': round(stage_y, 1), 'down': False}
                        action = f'wait{xc}'
        log.append({'n': n, 't': round(t, 3), 'player': (round(px, 1), round(py, 1)), 'next': action,
                    'inp': dict(inp),
                    'cols': [(c['xc'], None if c['gc'] is None else round(c['gc'], 1), None if c['gh'] is None else round(c['gh'], 1)) for c in cols_sorted]})
        n += 1


if __name__ == '__main__':
    S = requests.Session()
    r = S.post(solve.HOST + '/api/open', headers=solve.HEADERS, json={}, timeout=10, verify=False)
    st = r.json()['state']; solve.save('state_latest.json', st)
    print("before: rev", st['rev'], "round", st['round'], "wrong", st['wrong'])
    os.makedirs('frames_cross', exist_ok=True)
    done, nst, log = play(S, st, wait_t=float(sys.argv[1]) if len(sys.argv) > 1 else 5.5, save_dir='frames_cross')
    json.dump(log, open('crossing_log.json', 'w'))
    if nst:
        solve.save('state_latest.json', nst)
        print("after: rev", nst['rev'], "round", nst['round'], "wrong", nst['wrong'])
    for e in log[-30:]:
        print(f"t={e['t']:6.3f} player={e['player']} next={e['next']} inp={e['inp']}")
