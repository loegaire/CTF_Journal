import json, hashlib, hmac, struct, base64, zlib

ART = '/home/thinh/ctf/bypassctf/artifacts/47/Marlenes_Ledger.json'
_d = json.load(open(ART))
SALT = bytes.fromhex(_d['notebook']['salt'])
PAGES = _d['notebook']['pages']

def decrypt_page(idx_or_num, prev_answer):
    """idx_or_num: 0-based index into PAGES or 'number' match. Returns (page_obj, raw_json_obj)."""
    if isinstance(idx_or_num, int) and 0 <= idx_or_num < len(PAGES) and PAGES[idx_or_num].get('number') != idx_or_num+1:
        page = PAGES[idx_or_num]
    else:
        page = next(p for p in PAGES if p['number'] == idx_or_num)
    key = hashlib.sha256(prev_answer.encode() + SALT).digest()
    body = base64.b64decode(page['body'])
    out = b''; c = 0
    while len(out) < len(body):
        out += hmac.new(key, struct.pack('>H', page['number']) + struct.pack('>I', c), hashlib.sha256).digest()
        c += 1
    raw = zlib.decompress(bytes(a ^ b for a, b in zip(body, out)))
    assert hashlib.sha256(raw).hexdigest() == page['sha256'], 'sha mismatch page %d' % page['number']
    return page, json.loads(raw)

if __name__ == '__main__':
    print([p['number'] for p in PAGES])
    print('page1 keys', PAGES[0].keys())
    print('salt', SALT.hex())
