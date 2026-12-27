import json, zlib
from collections import defaultdict

def solve_note17(obj):
    e0 = obj['evidence'][0]['json']; e1 = obj['evidence'][1]['json']
    ex = e0['examples']; symbols = e0['symbols']
    lo, hi = e0['minimum_lexeme_length'], e0['maximum_lexeme_length']
    first = defaultdict(list); last = defaultdict(list)
    for e in ex:
        g, w = e['gloss'], e['encoded']
        first[g[0]].append(w); last[g[2]].append(w)
    def cands(words, side):
        cs = None
        for w in words:
            s = {w[:L] for L in range(lo, hi + 1)} if side == 'pre' else {w[-L:] for L in range(lo, hi + 1)}
            cs = s if cs is None else cs & s
        return cs
    code = {}
    for s in symbols:
        inter = cands(first[s], 'pre') & cands(last[s], 'suf')
        assert len(inter) == 1, (s, inter)
        code[s] = next(iter(inter))
    # Verify all examples
    for e in ex:
        g, w = e['gloss'], e['encoded']
        pred = code[g[0]] + code[g[1]] + code[g[2]]
        assert pred == w, ('example mismatch', e, pred)
    # Prefix-free & distinct
    vals = list(code.values())
    assert len(set(vals)) == len(vals)
    for a in vals:
        for b in vals:
            if a != b:
                assert not b.startswith(a), ('prefix violation', a, b)
    # Decode long inscription greedily
    enc = e1['encoded']
    # Build trie / greedy by sorted lengths; prefix-free greedy longest match is safe
    rev = {v: k for k, v in code.items()}
    msg = []; i = 0
    while i < len(enc):
        for L in range(hi, lo - 1, -1):
            if enc[i:i+L] in rev:
                msg.append(rev[enc[i:i+L]]); i += L; break
        else:
            raise ValueError('no match at %d' % i)
    message = ''.join(msg)
    assert len(message) == e1['symbol_count'], (len(message), e1['symbol_count'])
    crc = zlib.crc32(message.encode()) & 0xffffffff
    assert crc == e1['crc32'], (crc, e1['crc32'])
    answer = message + '|' + ','.join(code[s] for s in symbols)
    return {'code': code, 'message': message, 'symbol_count': len(message),
            'crc_ok': crc == e1['crc32'], 'answer': answer}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page17.json'))
    res = solve_note17(obj)
    print('symbol_count', res['symbol_count'], 'crc_ok', res['crc_ok'])
    print('message', res['message'])
    print('lexemes in symbol order', ','.join(res['code'][s] for s in obj['evidence'][0]['json']['symbols']))
    print('answer len', len(res['answer']))
