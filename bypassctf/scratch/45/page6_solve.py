#!/usr/bin/env python3
"""Page 6: convolutional encoder (memory 4, 3 parity channels with unknown masks+polarities)."""
import json, os, zlib, itertools

HERE = os.path.dirname(os.path.abspath(__file__))
MEM = 4
NCH = 3
MASK_BITS = 5

def popcount(x):
    return bin(x).count('1')

def load():
    p = json.load(open(os.path.join(HERE, 'page6.json')))
    ev = {e['name']: e for e in p['evidence']}
    return ev['known-experiments.json']['json'], ev['capture.json']['json']

def training_steps(training, interleaved):
    """Yield (x, [out bits per channel]) for each step of all experiments."""
    for tr in training:
        inp = [int(c) for c in tr['input']]
        out = [int(c) for c in tr['output']]
        L = len(inp)
        state = 0
        for t in range(L):
            x = ((state << 1) | inp[t]) & 31
            if interleaved:
                ch = out[3*t:3*t+3]
            else:
                ch = [out[c*L + t] for c in range(NCH)]
            yield x, ch
            state = x & 15

def recover_masks(steps):
    masks = []; pols = []; errs = []
    for c in range(NCH):
        best = None
        for mask in range(1, 32):
            for pol in (0, 1):
                e = 0
                for x, ch in steps:
                    pred = (popcount(x & mask) & 1) ^ pol
                    if pred != ch[c]:
                        e += 1
                if best is None or e < best[0]:
                    best = (e, mask, pol)
        errs.append(best[0]); masks.append(best[1]); pols.append(best[2])
    return masks, pols, errs

def viterbi(encoded_bits, masks, pols):
    """encoded_bits: list of 0/1, length 3*T (interleaved channel order). Start state 0."""
    T = len(encoded_bits) // 3
    obs = [encoded_bits[3*t:3*t+3] for t in range(T)]
    INF = 10**9
    # dp[state] = (cost, prev_state, input_bit)
    dp = [INF]*16; back = []
    dp[0] = 0
    for t in range(T):
        ndp = [INF]*16; nb = [None]*16
        o = obs[t]
        for s in range(16):
            if dp[s] >= INF: continue
            for b in (0, 1):
                x = ((s << 1) | b) & 31
                ns = x & 15
                cost = 0
                for c in range(NCH):
                    pred = (popcount(x & masks[c]) & 1) ^ pols[c]
                    cost += pred != o[c]
                tot = dp[s] + cost
                if tot < ndp[ns]:
                    ndp[ns] = tot; nb[ns] = (s, b)
        dp = ndp; back.append(nb)
    # require end state 0 (tail bits terminate in zero)
    if dp[0] >= INF:
        return None, None
    bits = []
    s = 0
    for t in range(T-1, -1, -1):
        ps, b = back[t][s]
        bits.append(b); s = ps
    bits.reverse()
    return bits, dp[0]

def decode_bits_to_bytes(bits):
    assert len(bits) % 8 == 0
    return bytes(int(''.join(str(b) for b in bits[i:i+8]), 2) for i in range(0, len(bits), 8))

def main():
    K, C = load()
    training = K['training']
    enc = [int(c) for c in C['encoded']]
    results = {}
    for interleaved in (True, False):
        steps = list(training_steps(training, interleaved))
        masks, pols, errs = recover_masks(steps)
        total = len(steps)
        print('interleaved', interleaved, 'masks', masks, 'pols', pols,
              'errors per ch', errs, 'of', total, '(%.2f%%)' % (100*sum(errs)/(3*total)))
        bits, cost = viterbi(enc, masks, pols)
        payload_bits = bits[:C['payload_bytes']*8]
        tail = bits[C['payload_bytes']*8:]
        data = decode_bits_to_bytes(payload_bits)
        msg = data[:-4]; crc_stored = int.from_bytes(data[-4:], 'big')
        crc_ok = (zlib.crc32(msg) & 0xffffffff) == crc_stored
        printable = sum(32 <= b < 127 for b in msg)
        print('   viterbi cost', cost, 'tail bits', tail, 'printable %d/%d' % (printable, len(msg)),
              'crc_ok', crc_ok, 'msg', msg[:50])
        results[interleaved] = (masks, pols, errs, bits, data, msg, crc_ok)
    for interleaved, (masks, pols, errs, bits, data, msg, crc_ok) in results.items():
        if crc_ok:
            ans = msg.decode('ascii') + '|' + ','.join(str(m) for m in masks) + '|' + ''.join(str(p) for p in pols)
            print('ANSWER:', ans)
            json.dump({'answer': ans, 'msg': msg.decode(), 'masks': masks, 'pols': pols,
                       'interleaved': interleaved}, open(os.path.join(HERE, 'page6_answer.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
