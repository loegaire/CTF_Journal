#!/usr/bin/env python3
"""Page 12: permuted-alphabet base32, CRC-valid records, join by order, decode archive."""
import json, os, base64, zlib, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
STD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'

def b32_std_nopad(raw):
    return base64.b32encode(raw).decode().rstrip('=')

def main():
    p = json.load(open(os.path.join(HERE, 'page12.json')))
    ev = {e['name']: e for e in p['evidence']}
    card = ev['card.json']['json']
    records = ev['records.json']['json']
    print('size', card['size'], 'nexamples', len(card['examples']), 'nrecords', len(records))
    # Infer alphabet permutation value -> char from examples
    val2char = {}
    ok = True
    for ex in card['examples']:
        raw = bytes.fromhex(ex['raw'])
        std = b32_std_nopad(raw)
        enc = ex['encoded']
        if len(std) != len(enc):
            print('len mismatch', len(std), len(enc), ex); ok = False; continue
        for sc, ec in zip(std, enc):
            v = STD.index(sc)
            if v in val2char and val2char[v] != ec:
                print('CONFLICT v', v, val2char[v], ec); ok = False
            val2char[v] = ec
    print('mapping complete:', len(val2char), 'consistent:', ok)
    print('val2char:', ''.join(val2char[i] for i in range(32)))
    print('unique chars:', len(set(val2char.values())))
    char2val = {c: v for v, c in val2char.items()}
    # validate all examples round-trip
    for ex in card['examples']:
        raw = bytes.fromhex(ex['raw'])
        std = b32_std_nopad(raw)
        pred = ''.join(val2char[STD.index(sc)] for sc in std)
        assert pred == ex['encoded'], (ex, pred)
    # CRC filter records
    valid = []
    for r in records:
        calc = zlib.crc32(r['content'].encode()) & 0xffffffff
        good = (calc == r['crc32'])
        print('order', r['order'], 'crc stored', r['crc32'], 'calc', calc, 'valid', good,
              'len', len(r['content']), 'head', r['content'][:20])
        if good:
            valid.append(r)
    byorder = {}
    for r in valid:
        byorder.setdefault(r['order'], []).append(r)
    print('valid orders:', {k: len(v) for k, v in byorder.items()})
    assert all(len(v) == 1 for v in byorder.values()), byorder
    orders = sorted(byorder)
    print('orders:', orders)
    joined = ''.join(byorder[o][0]['content'] for o in orders)
    print('joined length', len(joined))
    # convert permuted alphabet to std base32
    std_str = ''.join(STD[char2val[c]] for c in joined)
    # restore standard padding
    pad = (-len(std_str)) % 8
    std_padded = std_str + '=' * pad
    print('pad', pad, 'std len', len(std_padded))
    raw = base64.b32decode(std_padded)
    print('decoded len', len(raw), 'expected', card['size'])
    h = hashlib.sha256(raw).hexdigest()
    print('sha256', h, 'expected', card['archive_sha256'], 'match', h == card['archive_sha256'])
    if h == card['archive_sha256']:
        # size may be less than decoded; trim to size
        arc = raw[:card['size']]
        ans = arc[256:256+48].decode('ascii')
        print('ANSWER:', ans, 'len', len(ans))
        json.dump({'answer': ans, 'alphabet': ''.join(val2char[i] for i in range(32)), 'orders': orders},
                  open(os.path.join(HERE, 'page12_answer.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
