#!/usr/bin/env python3
"""Page 9: 7-symbol blocks: substitution bijection S then positional permutation pi."""
import json, os, hashlib
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    p = json.load(open(os.path.join(HERE, 'page9.json')))
    ev = {e['name']: e for e in p['evidence']}
    O = ev['observations.json']['json']
    alpha = O['alphabet']
    probes = O['probes']
    target = O['target']
    print('alpha', len(alpha), 'nprobes', len(probes), 'probe len', len(probes[0][0]),
          'target len', len(target), 'expected len', O.get('length'))
    B = 7
    pairs = []
    for inp, out in probes:
        assert len(inp) % B == 0 and len(out) == len(inp), (len(inp), len(out))
        for k in range(0, len(inp), B):
            pairs.append((inp[k:k+B], out[k:k+B]))
    print('num blocks', len(pairs))

    # model: out[i] = S(inp[pi[i]]) ; find pi[i] = j such that inp[j] -> out[i] is a function
    pi = [None]*B
    for i in range(B):
        good = []
        for j in range(B):
            m = {}
            ok = True
            for x, y in pairs:
                a, b = x[j], y[i]
                if a in m and m[a] != b:
                    ok = False; break
                m[a] = b
            if ok:
                good.append((j, m))
        print('out pos', i, 'consistent input positions:', [g[0] for g in good],
              [(g[0], len(g[1])) for g in good])
        assert len(good) == 1, good   # unique
        pi[i] = good[0][0]
        if i == 0:
            S = good[0][1]
    print('pi (out i <- in pi[i]):', pi)
    assert sorted(pi) == list(range(B)), pi
    # build full S from all pairings; verify bijection and consistency
    S = {}
    for x, y in pairs:
        for i in range(B):
            a = x[pi[i]]; b = y[i]
            if a in S: assert S[a] == b, (a, S[a], b)
            S[a] = b
    print('S size', len(S), 'bijective', len(set(S.values())) == len(S) == len(alpha))
    # check all probe blocks round-trip
    for x, y in pairs:
        pred = ''.join(S.get(x[pi[i]], '?') for i in range(B))
        assert pred == y, (x, y, pred)
    # inverse
    Sinv = {v: k for k, v in S.items()}
    # decrypt function for a block: x[pi[i]] = Sinv(y[i])
    def decrypt_block(y):
        x = ['?']*len(y)
        for i in range(len(y)):
            x[pi[i]] = Sinv[y[i]]
        return ''.join(x)

    # target: try full blocks then partial
    plain = ''
    for k in range(0, len(target), B):
        blk = target[k:k+B]
        if len(blk) == B:
            plain += decrypt_block(blk)
        else:
            print('partial block', repr(blk), 'len', len(blk))
            # possibilities: partial applies first len(blk) indices of pi
            for mode in ('first_n', 'inverse_first_n', 'no_perm'):
                if mode == 'first_n':
                    xs = ['?']*len(blk)
                    for i in range(len(blk)):
                        xs[pi[i]] = Sinv[blk[i]]
                    s = ''.join(xs)
                elif mode == 'inverse_first_n':
                    xs = ['?']*len(blk)
                    for i in range(len(blk)):
                        xs[i] = Sinv[blk[pi[i]]] if pi[i] < len(blk) else '?'
                    s = ''.join(xs)
                else:
                    s = ''.join(Sinv[c] for c in blk)
                print('  partial mode', mode, '->', s)
            plain += decrypt_block(blk) if len(blk) == B else ''
    print('plain blocks:', plain)
    # try possibilities for partial
    k = (len(target)//B)*B
    partial = target[k:]
    print('partial raw:', partial)
    # decrypt with first_n
    xs = ['?']*len(partial)
    for i in range(len(partial)):
        xs[pi[i]] = Sinv[partial[i]]
    print('first_n:', ''.join(xs))
    # what if target length intended 35 with padding? try appending padding symbols?
    for pad in alpha:
        for padlen in range(1, 8):
            t = target + pad*padlen
            if len(t) % B: continue
            out = ''
            for kk in range(0, len(t), B):
                out += decrypt_block(t[kk:kk+B])
            # check ascii
            if all(32 <= ord(c) < 127 for c in out):
                h = hashlib.sha256(out.rstrip(pad).encode()).hexdigest()
                if h == O['answer_sha256']:
                    print('PAD HIT', pad, padlen, repr(out))
    # direct candidates
    for cand in [plain, ''.join(xs)]:
        print('candidate', repr(cand), 'sha', hashlib.sha256(cand.encode()).hexdigest()[:16],
              'expected', O['answer_sha256'][:16])
    # target is padded to a multiple of 7 with trailing padding symbols; 'length' is the message length
    msg = plain[:O['length']]
    h = hashlib.sha256(msg.encode()).hexdigest()
    print('message(len=%d):' % len(msg), repr(msg), 'sha match', h == O['answer_sha256'])
    assert h == O['answer_sha256']
    json.dump({'answer': msg, 'pi': pi, 'S': S}, open(os.path.join(HERE, 'page9_answer.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
