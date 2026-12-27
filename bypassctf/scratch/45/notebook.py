#!/usr/bin/env python3
"""Notebook chain helper for challenge 45. Decrypt a page given previous answer."""
import json, hashlib, hmac, struct, base64, zlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WAV = os.path.abspath(os.path.join(HERE, '..', '..', 'artifacts', '45', 'Joels_Tuning_Fork.wav'))

def load_cfg():
    d = open(WAV, 'rb').read()
    o = 12
    while o + 8 <= len(d):
        cid = d[o:o+4]; sz = struct.unpack('<I', d[o+4:o+8])[0]
        if cid == b'qCFG':
            return json.loads(d[o+8:o+8+sz])
        o += 8 + sz + (sz & 1)
    raise RuntimeError('qCFG not found')

def decrypt_page(page, prev):
    nb = load_cfg()['notebook']
    salt = bytes.fromhex(nb['salt'])
    key = hashlib.sha256(prev.encode('utf-8') + salt).digest()
    body = base64.b64decode(page['body'])
    out = b''; c = 0
    while len(out) < len(body):
        out += hmac.new(key, struct.pack('>H', page['number']) + struct.pack('>I', c), hashlib.sha256).digest()
        c += 1
    pt = bytes(a ^ b for a, b in zip(body, out))
    raw = zlib.decompress(pt)
    assert hashlib.sha256(raw).hexdigest() == page['sha256'], 'sha256 mismatch'
    return raw

def get_page(n, prev):
    pages = load_cfg()['notebook']['pages']
    pg = [p for p in pages if p['number'] == n][0]
    return decrypt_page(pg, prev)

if __name__ == '__main__':
    n = int(sys.argv[1]); prev = sys.argv[2]
    raw = get_page(n, prev)
    open(os.path.join(HERE, 'page%d.json' % n), 'wb').write(raw)
    j = json.loads(raw)
    print('page', n, 'len', len(raw), 'keys', list(j.keys()))
    print('description:\n', j.get('description', '')[:4000])
    ev = j.get('evidence', [])
    print('evidence entries:', [(e.get('name'), len(e.get('base64', '')), {k: v for k, v in e.items() if k not in ('base64',)}) for e in ev])
    for k, v in j.items():
        if k not in ('description', 'evidence'):
            print(k, '=', str(v)[:500])
