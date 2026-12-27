#!/usr/bin/env python3
"""Test simple SHA-256 MAC forms against the guest token sig:
   sha256(k+msg), sha256(msg+k), with msg in {decoded payload bytes, b64 payload string}.
   Also with single-char separators. Wordlist candidates k (raw line bytes)."""
import sys, base64, hashlib, time, os

tok = open('/home/thinh/ctf/bypassctf/scratch/73/fresh_tok.txt').read().strip()
P64, S64 = tok.split('.')
P = base64.urlsafe_b64decode(P64 + '==')
SIG = base64.urlsafe_b64decode(S64 + '==')
assert len(SIG) == 32, len(SIG)
MSGS = [('P', P), ('P64', P64.encode())]
SEPS = [b'', b':', b'.', b'|', b' ']
FORMS = 2 * len(MSGS) * len(SEPS)

def check(w):
    for mn, m in MSGS:
        for sep in SEPS:
            if hashlib.sha256(w + sep + m).digest() == SIG:
                return ('k+sep+%s' % mn, sep)
            if hashlib.sha256(m + sep + w).digest() == SIG:
                return ('%s+sep+k' % mn, sep)
        # plain forms without sep covered by sep=b''
    return None

def run(path, limit=None):
    n = 0; t0 = time.time(); hit = None
    try:
        with open(path, 'rb') as f:
            for line in f:
                w = line.rstrip(b'\r\n')
                if not w or len(w) > 128: continue
                n += 1
                r = check(w)
                if r:
                    hit = (w, r); print('HIT', path, repr(w), r, flush=True); break
                if limit and n >= limit: break
    except Exception as e:
        print('ERR', path, e, flush=True)
    dt = time.time() - t0
    print(f'[{os.path.basename(path)}] tested {n} in {dt:.1f}s ({n/max(dt,1e-9):.0f}/s) hit={hit}', flush=True)
    return hit

if __name__ == '__main__':
    paths = sys.argv[1:] or [
        '/tmp/bb_custom.wl',
        '/home/thinh/.local/share/seclists/Passwords/Common-Credentials/100k-most-used-passwords-NCSC.txt',
        '/home/thinh/.local/share/seclists/Passwords/scraped-JWT-secrets.txt',
        '/usr/share/dict/words',
    ]
    for p in paths:
        if not os.path.exists(p):
            print('missing', p); continue
        if run(p): break
