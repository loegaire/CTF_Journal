#!/usr/bin/env python3
"""Solve chained-notebook challenge 48, note 16 (sensor parameter recovery).

Key insight: `divisors: [12, 48]` is the inclusive RANGE 12..48, not the set
{12, 48}.  The true divisor is 17.  The sensor readings obey a stride-4
second-order recurrence (after removing the known linear impulse forcing),
whose residual clusters tightly for the correct (divisor, clock shift).  That
cheap scan localises d and k; an exhaustive sweep over (initial_x, initial_v)
with mode-vote on bias then recovers the exact trajectory.
"""
import json
import sys
from collections import Counter

NOTE = '/home/thinh/ctf/bypassctf/scratch/notes/note16.json'
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch')
from notebook48 import load, page_decrypt  # noqa: E402


def get_data():
    note = json.load(open(NOTE))
    sj = [e for e in note['evidence'] if e['name'] == 'sensor.json'][0]['json']
    readings = sorted(sj['readings'], key=lambda r: r['tick'])
    return note, sj, readings


def residual_cluster_scan(sj, readings, width=40.0):
    """Return scored (count, divisor, shift) candidates using the stride-4
    linear-recurrence residual of the readings after subtracting known
    impulse forcing (floor quantisation leaves only small bounded noise)."""
    imp = sj['impulses']
    T = len(imp)
    ticks = [r['tick'] for r in readings]
    sens = [r['sensor'] for r in readings]
    lo, hi = sj['divisors'] if len(sj['divisors']) == 2 else (min(sj['divisors']), max(sj['divisors']))
    cands = []
    for div in range(lo, hi + 1):
        a = 2.0 - 1.0 / div
        c = a**4 - 4.0 * a * a + 2.0  # trace of 4-step homogeneous operator
        k_vals = range(min(sj['clock_shifts']), max(sj['clock_shifts']) + 1)
        for k in k_vals:
            pts = [t + k for t in ticks]
            if min(pts) < 0 or max(pts) >= T:
                continue
            maxp = max(pts)
            xl = {-2: 0.0, -1: 0.0}
            for t in range(maxp + 1):
                xl[t] = a * xl[t - 1] - xl[t - 2] + (imp[t] if t < T else 0)
            y = [xl[p] for p in pts]
            W = [y[i + 2] - c * y[i + 1] + y[i] for i in range(len(y) - 2)]
            Q = sorted(sens[i + 2] - c * sens[i + 1] + sens[i] - 2.0 * W[i]
                       for i in range(len(sens) - 2))
            best = 0
            for i in range(len(Q)):
                cnt = sum(1 for q in Q if 0.0 <= q - Q[i] <= width)
                if cnt > best:
                    best = cnt
            cands.append((best, div, k))
    cands.sort(reverse=True)
    return cands


def brute_force(sj, readings, div, k):
    """Exhaustively recover (x0, v0, gain, bias) for a given (divisor, shift)."""
    imp = sj['impulses']
    T = len(imp)
    ticks = [r['tick'] for r in readings]
    sens = [r['sensor'] for r in readings]
    pts = [t + k for t in ticks]
    x0lo, x0hi = sj['initial_x_bounds']
    v0lo, v0hi = sj['initial_v_bounds']
    vflo, vfhi = sj['final_velocity_bounds']
    need = len(readings) - sj['corrupt_count']
    for g in sj['gain_options']:
        # parity pre-filter: at least `need` readings must share one residue mod g
        residue_best = max(Counter(s % g for s in sens).values())
        if residue_best < need:
            continue
        for x0 in range(x0lo, x0hi + 1):
            for v0 in range(v0lo, v0hi + 1):
                x, v = x0, v0
                xs = {-1: x}
                for t in range(T):
                    v = v + imp[t] - (x // div)
                    x = x + v
                    xs[t] = x
                if xs[T - 1] != sj['final_position']:
                    continue
                if not (vflo <= v <= vfhi):
                    continue
                votes = Counter(sens[i] - g * xs[pts[i]] for i in range(len(pts)))
                bias, cnt = votes.most_common(1)[0]
                if cnt >= need:
                    bad = sorted(ticks[i] for i in range(len(pts))
                                 if sens[i] != g * xs[pts[i]] + bias)
                    return dict(x0=x0, v0=v0, d=div, vf=v, k=k, gain=g,
                                bias=bias, corrupt=bad, matches=cnt)
    return None


def canonical(sol):
    corrupt = ','.join(str(t) for t in sorted(sol['corrupt']))
    return (f"{sol['x0']},{sol['v0']},{sol['d']},{sol['vf']},"
            f"{sol['k']},{sol['gain']},{sol['bias']}|{corrupt}")


def main():
    note, sj, readings = get_data()
    print('residual cluster candidates (count, divisor, shift):')
    cands = residual_cluster_scan(sj, readings)
    for c in cands[:8]:
        print(' ', c)
    sol = None
    for cnt, div, k in cands:
        if cnt < 8:
            break
        sol = brute_force(sj, readings, div, k)
        if sol:
            break
    assert sol, 'no solution found'
    ans = canonical(sol)
    print('solution:', sol)
    print('answer  :', ans)

    # Serialize for downstream notebook chaining.
    page17 = page_decrypt(load()['notebook'], 17, ans)
    print('page17 note:', page17.get('note'))
    assert page17.get('note') == 17
    json.dump({'16': ans}, open('/home/thinh/ctf/bypassctf/scratch/n16_answer.json', 'w'))
    print('saved scratch/n16_answer.json')


if __name__ == '__main__':
    main()
