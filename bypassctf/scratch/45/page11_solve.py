#!/usr/bin/env python3
"""Page 11: 8-byte word column permutation + XOR mask, lanes -> archive -> answer at offset 256."""
import json, os, base64, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    p = json.load(open(os.path.join(HERE, 'page11.json')))
    ev = {e['name']: e for e in p['evidence']}
    card = ev['card.json']['json']
    print('card meta:', {k: v for k, v in card.items() if k != 'calibration'})
    cal = card['calibration']
    W = card['width']  # 8
    print('n calibration', len(cal), 'faults', card['faults'], 'width', W)
    # lanes
    lanes = []
    for k in range(8):
        raw = base64.b64decode(ev['lanes/%d.bin' % k]['base64'])
        lanes.append(raw)
        print('lane', k, 'len', len(raw), 'first8', raw[:8].hex())
    # infer mapping: emitted column c = orig col i XOR mask[c]
    mapping = []
    for c in range(W):
        best = None
        for i in range(W):
            counts = {}
            for orig_hex, emit_hex in cal:
                o = bytes.fromhex(orig_hex); e = bytes.fromhex(emit_hex)
                m = o[i] ^ e[c]
                counts[m] = counts.get(m, 0) + 1
            m, cnt = max(counts.items(), key=lambda kv: kv[1])
            if best is None or cnt > best[0]:
                best = (cnt, i, m)
        cnt, i, m = best
        mapping.append((i, m, cnt))
        print('emitted col', c, '<- orig col', i, 'mask 0x%02x' % m, 'matches', cnt, '/', len(cal))
    assert sorted(i for i, _, _ in mapping) == list(range(W)), mapping
    # count mismatches
    mism = 0
    bad_vecs = set()
    for idx, (orig_hex, emit_hex) in enumerate(cal):
        o = bytes.fromhex(orig_hex); e = bytes.fromhex(emit_hex)
        for c, (i, m, _) in enumerate(mapping):
            if (o[i] ^ m) != e[c]:
                mism += 1; bad_vecs.add(idx)
    print('total mismatched cells', mism, 'bad vectors', len(bad_vecs), sorted(bad_vecs))
    # reconstruct original words
    nwords = len(lanes[0])
    assert all(len(l) == nwords for l in lanes)
    print('nwords', nwords, 'total bytes', nwords * W)
    # lane[c][w] is emitted column c of word w -> orig[i] = lane[c][w] ^ mask
    c_for_i = {}
    for c, (i, m, _) in enumerate(mapping):
        c_for_i[i] = (c, m)
    stream = bytearray()
    for w in range(nwords):
        word = bytearray(W)
        for i in range(W):
            c, m = c_for_i[i]
            word[i] = lanes[c][w] ^ m
        stream += word
    size = card['size']
    print('reconstructed stream len', len(stream), 'size', size, 'tail after size', stream[size:].hex())
    arc = bytes(stream[:size])
    h = hashlib.sha256(arc).hexdigest()
    print('archive sha256', h, 'expected', card['archive_sha256'], 'match', h == card['archive_sha256'])
    print('tail nonzero?', any(stream[size:]))
    if h == card['archive_sha256']:
        ans = arc[256:256+48].decode('ascii')
        print('ANSWER:', ans)
        json.dump({'answer': ans, 'mapping': mapping, 'archive': arc.hex()},
                  open(os.path.join(HERE, 'page11_answer.json'), 'w'), indent=1)
        open(os.path.join(HERE, 'page11_archive.bin'), 'wb').write(arc)

if __name__ == '__main__':
    main()
