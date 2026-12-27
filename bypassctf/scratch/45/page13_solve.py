#!/usr/bin/env python3
"""Page 13: phase-increment symbols (quarter-turn increments), pilot-derived permutation, target decode."""
import json, os, hashlib, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

def block_corrs(x, B, binv):
    n = np.arange(B)
    e = np.exp(-2j * np.pi * binv * n / B)
    return np.array([np.dot(x[k*B:(k+1)*B], e) for k in range(len(x)//B)])

def main():
    p = json.load(open(os.path.join(HERE, 'page13.json')))
    ev = {e['name']: e for e in p['evidence']}
    O = ev['observations.json']['json']
    B = O['block_samples']; binv = O['bin']
    pil = np.array(O['pilot'], float); tgt = np.array(O['target'], float)
    txt = O['pilot_text']
    print('B', B, 'bin', binv, 'pilot blocks', len(pil)//B, 'text', len(txt),
          'target blocks', len(tgt)//B, 'answer_sha', O['answer_sha256'][:16])
    c = block_corrs(pil, B, binv)
    ph = np.unwrap(np.angle(c))
    dq = np.diff(ph) / (np.pi/2)
    qt = np.round(dq).astype(int) % 4
    print('pilot qt (block k+1 vs k):', list(qt[:24]))
    # map: qt[k] corresponds to txt[k+1] per earlier alignment; verify all
    from collections import defaultdict
    m = defaultdict(set)
    for k in range(len(qt)):
        m[int(txt[k+1])].add(int(qt[k]))
    print('digit -> qt sets (align k+1):', dict(m))
    assert all(len(v) == 1 for v in m.values())
    dig2turn = {d: next(iter(v)) for d, v in m.items()}
    assert sorted(dig2turn.values()) == [0,1,2,3]
    print('digit->turn:', dig2turn)
    # sanity: first symbol alignment check via absolute phase
    print('ph[0]/(pi/2) =', ph[0]/(np.pi/2), '(mod 4 =', (ph[0]/(np.pi/2))%4, ')')
    # also check the alternative alignment (k) fails
    m2 = defaultdict(set)
    for k in range(len(qt)):
        m2[int(txt[k])].add(int(qt[k]))
    print('align k sets:', {k: v for k, v in m2.items()})

    turn2dig = {v: k for k, v in dig2turn.items()}
    # target: block 0 reference; increments qt[k] = target block k+1 vs k -> data symbol k
    ct = block_corrs(tgt, B, binv)
    pt = np.unwrap(np.angle(ct))
    dqt = np.diff(pt) / (np.pi/2)
    qtr = np.round(dqt).astype(int) % 4
    resid = np.abs(dqt - np.round(dqt))
    print('target n increments', len(qtr), 'max residual %.3f' % resid.max(),
          'mean %.3f' % resid.mean())
    digs = [turn2dig[q] for q in qtr]
    print('first 24 dibits:', digs[:24])
    # bytes: 4 dibits per byte, most significant dibit first
    nbytes = len(digs)//4
    data = bytearray()
    for i in range(nbytes):
        b = (digs[4*i] << 6) | (digs[4*i+1] << 4) | (digs[4*i+2] << 2) | digs[4*i+3]
        data.append(b)
    print('nbytes', len(data))
    print('data:', bytes(data))
    try:
        msg = data.decode('ascii')
        h = hashlib.sha256(msg.encode()).hexdigest()
        print('sha:', h, 'expected', O['answer_sha256'], 'match', h == O['answer_sha256'])
        if h == O['answer_sha256']:
            print('ANSWER:', msg)
            json.dump({'answer': msg, 'dig2turn': dig2turn}, open(os.path.join(HERE, 'page13_answer.json'), 'w'), indent=1)
    except Exception as e:
        print('not ascii', e)
        # try alternative dibit ordering / bit significance
        for order in ('reversed_dibits', 'lsb_first'):
            if order == 'reversed_dibits':
                dd = digs[::-1]
            else:
                dd = digs
            out = bytearray()
            for i in range(len(dd)//4):
                if order == 'reversed_dibits':
                    b = (dd[4*i] << 6) | (dd[4*i+1] << 4) | (dd[4*i+2] << 2) | dd[4*i+3]
                else:
                    b = (dd[4*i] << 0) | (dd[4*i+1] << 2) | (dd[4*i+2] << 4) | (dd[4*i+3] << 6)
                out.append(b)
            print(order, bytes(out))

if __name__ == '__main__':
    main()
