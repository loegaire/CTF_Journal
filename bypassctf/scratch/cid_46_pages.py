#!/usr/bin/env python3
"""Generic page decrypt helper for challenge 46.
Usage: python3 cid_46_pages.py <page_number> <previous_answer_string>
Writes dumps/46_unlocked/page_<n>.txt and prints it.
"""
import sqlite3, json, hashlib, hmac, zlib, base64, struct, sys, os

DB = 'artifacts/files/46_Quarantine_Ward_Six.sqlite'
OUTDIR = 'dumps/46_unlocked'

con = sqlite3.connect(DB)
row = con.execute("select body from sealed_notes").fetchone()
notes = json.loads(row[0])
salt = bytes.fromhex(notes['salt'])
pages = {p['number']: p for p in notes['pages']}

def decrypt(prev, n):
    page = pages[n]
    ct = base64.b64decode(page['body'])
    key = hashlib.sha256(prev.encode() + salt).digest()
    ks = b''
    c = 0
    while len(ks) < len(ct):
        ks += hmac.new(key, struct.pack('>H', n) + struct.pack('>I', c), hashlib.sha256).digest()
        c += 1
    pt = bytes(a ^ b for a, b in zip(ct, ks))
    dec = zlib.decompress(pt)
    assert hashlib.sha256(dec).hexdigest() == page['sha256'], (n, 'sha mismatch')
    return dec

if __name__ == '__main__':
    n = int(sys.argv[1])
    prev = sys.argv[2] if len(sys.argv) > 2 else ''
    dec = decrypt(prev, n)
    os.makedirs(OUTDIR, exist_ok=True)
    path = f'{OUTDIR}/page_{n}.txt'
    with open(path, 'wb') as f:
        f.write(dec)
    print(f'Wrote {path} ({len(dec)} bytes)')
    try:
        print(dec.decode())
    except UnicodeDecodeError:
        print(dec[:200])
