#!/usr/bin/env python3
"""Page 10: fixed 32-bit permutation + XOR mask; 9 probe output bit errors; target = LE ASCII cells."""
import json, os, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    p = json.load(open(os.path.join(HERE, 'page10.json')))
    ev = {e['name']: e for e in p['evidence']}
    O = ev['observations.json']['json']
    probes = O['probes']; target = O['target']
    print('nprobes', len(probes), 'target cells', len(target))
    NB = 32
    # For each output bit i, find input bit j and mask_i maximizing constancy of out_i XOR in_j
    perm = [None]*NB; mask = [0]*NB
    for i in range(NB):
        best = None
        for j in range(NB):
            c0 = c1 = 0
            for inp, out in probes:
                b = ((out >> i) & 1) ^ ((inp >> j) & 1)
                if b: c1 += 1
                else: c0 += 1
            m = 0 if c0 >= c1 else 1
            cnt = max(c0, c1)
            if best is None or cnt > best[0]:
                best = (cnt, j, m)
        cnt, j, m = best
        perm[i] = j; mask[i] = m
        if i < 5 or i > 28:
            print('out bit', i, '<- in bit', j, 'mask', m, 'consistency', cnt, '/', len(probes))
    print('perm:', perm)
    print('bijective:', sorted(perm) == list(range(NB)))
    print('mask: 0x%08x' % sum(m << i for i, m in enumerate(mask)))
    # Count errors implied
    errs = 0
    for inp, out in probes:
        # predicted output
        pred = 0
        for i in range(NB):
            bit = ((inp >> perm[i]) & 1) ^ mask[i]
            pred |= bit << i
        errs += bin(pred ^ out).count('1')
    print('total bit mismatches over probes:', errs, '(expected 9)')
    # inverse: input bit j gets value out_i XOR mask_i where perm[i]=j
    inv_perm = [0]*NB
    for i in range(NB):
        inv_perm[perm[i]] = i
    vals = []
    for y in target:
        x = 0
        for j in range(NB):
            i = inv_perm[j]
            bit = ((y >> i) & 1) ^ mask[i]
            x |= bit << j
        vals.append(x)
    print('decoded cells hex:', [hex(v) for v in vals])
    data = b''.join(v.to_bytes(4, 'little') for v in vals)
    print('data:', data)
    msg = data.decode('ascii')
    h = hashlib.sha256(msg.encode()).hexdigest()
    print('sha:', h, 'expected', O['answer_sha256'], 'match', h == O['answer_sha256'])
    if h == O['answer_sha256']:
        print('ANSWER:', msg)
        json.dump({'answer': msg, 'perm': perm, 'mask': mask}, open(os.path.join(HERE, 'page10_answer.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
