#!/usr/bin/env python3
"""Page 4: faulty Hamming(7,4) serializer. Recover permutation+polarity, restore words, decode."""
import json, os, zlib, itertools

HERE = os.path.dirname(os.path.abspath(__file__))

def canon_codeword(n):
    """Hamming(7,4): positions 1,2,4 even parity; data at 3,5,6,7 MSB-first. Returns 7 bits (positions 1..7)."""
    d3 = (n >> 3) & 1  # MSB
    d5 = (n >> 2) & 1
    d6 = (n >> 1) & 1
    d7 = n & 1
    p1 = d3 ^ d5 ^ d7
    p2 = d3 ^ d6 ^ d7
    p4 = d5 ^ d6 ^ d7
    return [p1, p2, d3, p4, d5, d6, d7]

def hamming_decode(c):
    """c: 7 bits positions 1..7. Correct <=1 error, return nibble."""
    c = list(c)
    s1 = c[0] ^ c[2] ^ c[4] ^ c[6]
    s2 = c[1] ^ c[2] ^ c[5] ^ c[6]
    s4 = c[3] ^ c[4] ^ c[5] ^ c[6]
    err = s1 * 1 + s2 * 2 + s4 * 4
    if err:
        c[err - 1] ^= 1
    assert (c[0]^c[2]^c[4]^c[6]) == 0 and (c[1]^c[2]^c[5]^c[6]) == 0 and (c[3]^c[4]^c[5]^c[6]) == 0
    return (c[2] << 3) | (c[4] << 2) | (c[5] << 1) | c[6], err

def load():
    p = json.load(open(os.path.join(HERE, 'page4.json')))
    ev = {e['name']: e for e in p['evidence']}
    cal = ev['codebook-calibration.json']['json']
    cap = ev['capture.json']['json']
    return cal, cap

def infer_serializer(cal):
    training = cal['training']
    # for each exported position j, find canonical i and polarity p maximizing matches
    perm = [None]*7; pol = [None]*7
    margins = []
    for j in range(7):
        best = []
        for i in range(7):
            c0 = c1 = 0
            for nib, obs in training:
                cw = canon_codeword(nib)
                v = obs[j] ^ cw[i]
                if v == 0: c0 += 1
                else: c1 += 1
            for p, cnt in ((0, c0), (1, c1)):
                best.append((cnt, i, p))
        best.sort(reverse=True)
        margins.append((best[0], best[1]))
        perm[j] = best[0][1]; pol[j] = best[0][2]
    return perm, pol, margins

def main():
    cal, cap = load()
    training = cal['training']
    print('training samples', len(training))
    perm, pol, margins = infer_serializer(cal)
    print('perm (exported j -> canonical i):', perm)
    print('pol bits:', pol)
    for j, (b0, b1) in enumerate(margins):
        print('  j', j, 'best', b0, 'second', b1, 'margin', b0[0]-b1[0])
    assert sorted(perm) == list(range(7)), perm
    # consistency check: with this serializer, how many training samples have 0 or 1 error?
    from collections import Counter
    cnt = Counter()
    for nib, obs in training:
        cw = canon_codeword(nib)
        restored = [0]*7
        for j in range(7):
            restored[perm[j]] = obs[j] ^ pol[j]
        errs = sum(a ^ b for a, b in zip(restored, cw))
        cnt[errs] += 1
    print('training error histogram after inverse serializer:', dict(cnt))

    # --- capture ---
    W = cap['word_count']
    bits = cap['bits']
    planes = cap['planes']
    print('W', W, 'bits len', len(bits), 'planes', planes)
    tag2actual = {d['tag']: d['actual_plane'] for d in cal['plane_tags']}
    print('tag2actual', tag2actual)
    assert len(planes) == 7 and len(bits) == 7*W

    def reconstruct(plane_export_mode, perm_mode):
        """plane_export_mode: how to map plane k to exported bit position j.
        'actual' -> j = tag2actual[planes[k]]; 'order' -> j = k.
        perm_mode: 'direct' -> restored[perm[j]] = obs[j]^pol[j]; 'inverse' -> restored[j] = obs[perm[j]]^pol[j]."""
        words = []
        for w in range(W):
            obs = [0]*7
            for k in range(7):
                b = int(bits[k*W + w])
                j = tag2actual[planes[k]] if plane_export_mode == 'actual' else k
                obs[j] = b
            restored = [0]*7
            if perm_mode == 'direct':
                for j in range(7):
                    restored[perm[j]] = obs[j] ^ pol[j]
            else:
                for j in range(7):
                    restored[j] = obs[perm[j]] ^ pol[j]
            words.append(restored)
        return words

    for pm in ('actual', 'order'):
        for perm_mode in ('direct', 'inverse'):
            words = reconstruct(pm, perm_mode)
            # syndrome stats
            syn = Counter()
            fixed = 0; bad = 0
            nibs = []
            for c in words:
                s1 = c[0]^c[2]^c[4]^c[6]; s2 = c[1]^c[2]^c[5]^c[6]; s4 = c[3]^c[4]^c[5]^c[6]
                err = s1*1 + s2*2 + s4*4
                syn[err] += 1
                if err: fixed += 1
                n, _ = hamming_decode(c)
                nibs.append(n)
            data = bytes((nibs[i] << 4) | nibs[i+1] for i in range(0, len(nibs), 2))
            msg, crc_stored = data[:len(data)-4], int.from_bytes(data[-4:], 'big')
            okcrc = (zlib.crc32(msg) & 0xffffffff) == crc_stored
            printable = sum(32 <= b < 127 for b in msg)
            print('mode', pm, perm_mode, 'syndrome hist', dict(syn), 'fixed', fixed,
                  'printable %d/%d' % (printable, len(msg)), 'crc_ok', okcrc, 'crc_stored', hex(crc_stored))
            if okcrc:
                print('MESSAGE:', msg)
                permstr = ','.join(str(x) for x in perm)
                polstr = ''.join(str(x) for x in pol)
                ans = msg.decode('ascii') + '|' + permstr + '|' + polstr
                print('ANSWER:', ans)
                json.dump({'answer': ans, 'msg': msg.decode(), 'perm': perm, 'pol': pol,
                           'plane_export_mode': pm, 'perm_mode': perm_mode},
                          open(os.path.join(HERE, 'page4_answer.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
