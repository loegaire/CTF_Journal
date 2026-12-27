#!/usr/bin/env python3
"""Page 16: canonical Huffman, 4 unknown lengths (multiset 4,5,6,7), 4-lane split, two bit bursts."""
import json, os, zlib, itertools

HERE = os.path.dirname(os.path.abspath(__file__))

def build_codes(lengths):
    """Canonical Huffman: sort by (length, ASCII), code 0 first, shift on length increase."""
    chars = sorted(lengths, key=lambda c: (lengths[c], ord(c)))
    code = 0; prev_len = 0
    table = {}   # (length, code) -> char
    for c in chars:
        L = lengths[c]
        if L > prev_len:
            code <<= (L - prev_len)
        table[(L, code)] = c
        code += 1
        prev_len = L
    return table

def deinterleave(T, lanes=4):
    L = len(T)
    lane_lens = [(L - i + lanes - 1)//lanes for i in range(lanes)]
    lanes_data = []; pos = 0
    for n in lane_lens:
        lanes_data.append(T[pos:pos+n]); pos += n
    out = [None]*L
    for i in range(lanes):
        ld = lanes_data[i]
        for k, b in enumerate(ld):
            out[i + lanes*k] = b
    assert all(b is not None for b in out)
    return ''.join(out)

def huffman_decode(S, table, maxlen, want_chars):
    """Decode MSB-first; return (plaintext, endpos) or None on invalid."""
    # organize table by length for lookup
    bylen = {}
    for (L, code), ch in table.items():
        bylen.setdefault(L, {})[code] = ch
    lens = sorted(bylen)
    out = []; pos = 0; n = len(S)
    while pos < n:
        found = None
        for L in lens:
            if pos + L > n: break
            code = int(S[pos:pos+L], 2)
            if code in bylen[L]:
                found = (bylen[L][code], L); break
        if found is None:
            return None
        ch, L = found
        out.append(ch); pos += L
        if len(out) > want_chars:
            return None
    if pos != n or len(out) != want_chars:
        return None
    return ''.join(out)

def main():
    p = json.load(open(os.path.join(HERE, 'page16.json')))
    ev = {e['name']: e for e in p['evidence']}
    D = ev['telegraph.json']['json']
    pl = D['partial_lengths']
    missing = [c for c, v in pl.items() if v is None]
    multiset = D['erased_length_multiset']
    T = D['transmitted_bits']
    windows = D['burst_windows']
    blens = D['burst_lengths']
    want_len = D['plaintext_length']
    crc_target = D['crc32']
    print('missing', missing, 'multiset', multiset, 'T len', len(T),
          'windows', windows, 'blens', blens, 'want_len', want_len, 'crc', crc_target)
    # precompute burst candidates (position tuples) per window
    def burst_positions(win):
        lo, hi = win
        out = []
        for L in blens:
            for s in range(lo, hi - L + 1):
                out.append((s, L))
        return out
    cands0 = burst_positions(windows[0])
    cands1 = burst_positions(windows[1])
    print('burst candidate counts', len(cands0), len(cands1))
    hits = []
    for perm in itertools.permutations(multiset):
        lengths = dict(pl)
        for c, L in zip(missing, perm):
            lengths[c] = L
        table = build_codes(lengths)
        for (s0, l0) in cands0:
            # apply burst0 lazily: create T1
            T1 = list(T)
            for i in range(s0, s0+l0):
                T1[i] = '1' if T1[i] == '0' else '0'
            T1s = ''.join(T1)
            for (s1, l1) in cands1:
                T2 = list(T1s)
                for i in range(s1, s1+l1):
                    T2[i] = '1' if T2[i] == '0' else '0'
                S = deinterleave(''.join(T2), D['lanes'])
                msg = huffman_decode(S, table, len(T), want_len)
                if msg is None:
                    continue
                if (zlib.crc32(msg.encode()) & 0xffffffff) == crc_target:
                    print('HIT perm', dict(zip(missing, perm)), 'bursts', (s0, l0), (s1, l1))
                    print('msg:', msg)
                    hits.append((perm, (s0, l0), (s1, l1), msg))
    print('hits', len(hits))
    for perm, b0, b1, msg in hits:
        lengths = dict(pl)
        for c, L in zip(missing, perm): lengths[c] = L
        miss_sorted = sorted(missing, key=ord)
        lender = ','.join('%s:%d' % (c, lengths[c]) for c in miss_sorted)
        ans = msg + '|' + '%d:%d,%d:%d' % (b0[0], b0[1], b1[0], b1[1]) + '|' + lender
        print('ANSWER:', ans)
        json.dump({'answer': ans, 'msg': msg, 'bursts': [b0, b1],
                   'lengths': {c: lengths[c] for c in miss_sorted}},
                  open(os.path.join(HERE, 'page16_answer.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
