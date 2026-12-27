#!/usr/bin/env python3
"""Page 15: fragmented archive blocks, two revisions, whiten/runlength/xordelta, CRC chain."""
import json, os, base64, struct, zlib, hashlib, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def parse_fragment(f):
    """Return list of valid candidate block dicts (rev A and B) for one fragment."""
    outs = []
    if len(f) < 8:
        return outs
    header = f[:8]; payload = f[8:]
    for rev in ('A', 'B'):
        if rev == 'A':
            parent, ordinal = header[0], header[1]
            plen = struct.unpack('<H', header[2:4])[0]
            crc = struct.unpack('<I', header[4:8])[0]
        else:
            crc = struct.unpack('>I', header[0:4])[0]
            ordinal = header[4]; parent = header[5]
            plen = struct.unpack('>H', header[6:8])[0]
        if plen != len(payload) or ordinal > 7:
            continue
        key = (parent ^ ((ordinal * 29) & 255)) & 255
        w = bytes(b ^ key for b in payload)
        if len(w) % 2:
            continue
        ex = bytearray(); ok = True
        for i in range(0, len(w), 2):
            if rev == 'A':
                cnt, val = w[i], w[i+1]
            else:
                val, cnt = w[i], w[i+1]
            if cnt == 0:
                ok = False; break
            ex += bytes([val]) * cnt
        if not ok:
            continue
        plain = bytearray(); prev = 0
        for b in ex:
            b ^= prev
            plain.append(b); prev = b
        plain = bytes(plain)
        if (zlib.crc32(plain) & 0xffffffff) != crc:
            continue
        outs.append(dict(rev=rev, parent=parent, ordinal=ordinal, crc=crc, plain=plain))
    return outs

def main():
    p = json.load(open(os.path.join(HERE, 'page15.json')))
    ev = {e['name']: e for e in p['evidence']}
    card = ev['directory-card.json']['json']
    frags = []
    k = 0
    while True:
        e = ev.get('fragments/%03d.bin' % k)
        if e is None:
            break
        frags.append(base64.b64decode(e['base64']))
        k += 1
    print('fragments', len(frags), 'card', card)
    cands = []
    for idx, f in enumerate(frags):
        for c in parse_fragment(f):
            c['frag'] = idx
            cands.append(c)
    print('valid candidates', len(cands))
    nblocks = card['blocks']
    term = card['terminal_crc32']
    sha_target = card['archive_sha256']

    # index candidates by (ordinal, parent)
    from collections import defaultdict
    by_op = defaultdict(list)
    for c in cands:
        by_op[(c['ordinal'], c['parent'])].append(c)

    # DFS chains
    sols = []
    def dfs(pos, prev_crc, chain):
        if pos == nblocks:
            concat = b''.join(c['plain'] for c in chain)
            h = hashlib.sha256(concat).hexdigest()
            if h == sha_target:
                sols.append(list(chain))
                print('SHA HIT chain len', len(chain), 'last crc', hex(chain[-1]['crc']),
                      'term', term, 'concat len', len(concat))
            return
        ordinal = pos % 8
        parent = 0 if pos == 0 else (prev_crc & 0xff)
        for c in by_op.get((ordinal, parent), []):
            # avoid reusing the same fragment? genuine chain should use distinct fragments but
            # don't assume; stats will show
            chain.append(c)
            dfs(pos + 1, c['crc'], chain)
            chain.pop()
    dfs(0, None, [])
    print('solutions found:', len(sols))
    for s in sols:
        concat = b''.join(c['plain'] for c in s)
        print('chain frags:', [c['frag'] for c in s])
        print('revs:', ''.join(c['rev'] for c in s))
        print('concat len', len(concat), 'last crc', hex(s[-1]['crc']), 'terminal_match', s[-1]['crc'] == term)
        print('concat:', concat[:200])
    if sols:
        s = sols[0]
        concat = b''.join(c['plain'] for c in s)
        ans = concat.decode('ascii', 'replace')
        print('ANSWER:', ans)
        json.dump({'answer': ans, 'chain_frags': [c['frag'] for c in s],
                   'revs': [c['rev'] for c in s]},
                  open(os.path.join(HERE, 'page15_answer.json'), 'w'), indent=1)
    return sols

if __name__ == '__main__':
    main()
