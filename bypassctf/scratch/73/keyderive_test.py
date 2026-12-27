#!/usr/bin/env python3
"""Test KDF-style derived signing keys over wordlists:
   key = sha256(w).digest() / hexdigest() / b64, md5, sha1, sha512 halves,
   with HMAC-SHA256 / sha256(key+msg) / sha256(msg+key) over the token messages.
"""
import sys, base64, hashlib, hmac, time, os

TOK = "eyJ0eXAiOiJndWVzdCIsInN1YiI6Imd1ZXN0LTYzZDhiYTI0IiwiaWF0IjoxNzk4MzIyNTMyfQ.fJqRYQ43DwKJdygCfh7iKkKEkf2oXvBVtB_8LE0px5o"
P64, S64 = TOK.split(".")
P = base64.urlsafe_b64decode(P64 + "==")
SIG = base64.urlsafe_b64decode(S64 + "==")
MSGS = {"P": P, "pb64": P64.encode(), "pb64pad": (P64 + "==").encode()}

def derivations(w):
    h256 = hashlib.sha256(w).digest()
    out = [h256, h256.hex().encode(), base64.b64encode(h256)]
    hmd5 = hashlib.md5(w).digest()
    out.append(hmd5); out.append(hmd5.hex().encode())
    h1 = hashlib.sha1(w).digest(); out.append(h1); out.append(h1.hex().encode())
    h512 = hashlib.sha512(w).digest(); out.append(h512[:32]); out.append(h512[32:])
    out.append(w)  # plain word too (redundant with hashcat, cheap)
    return out

def check_word(w):
    for k in derivations(w):
        for mn, m in MSGS.items():
            if hmac.digest(k, m, 'sha256') == SIG:
                return ('hmac', k, mn)
            if hashlib.sha256(k + m).digest() == SIG:
                return ('k+m', k, mn)
            if hashlib.sha256(m + k).digest() == SIG:
                return ('m+k', k, mn)
    return None

def run(path, limit=None):
    n = 0; t0 = time.time(); hit = None
    try:
        with open(path, 'rb') as f:
            for line in f:
                w = line.rstrip(b'\r\n')
                if not w or len(w) > 128:
                    continue
                n += 1
                r = check_word(w)
                if r:
                    hit = (w, r); print("HIT", path, w, r, flush=True); break
                if limit and n >= limit: break
    except Exception as e:
        print("ERR", path, e, flush=True)
    dt = time.time() - t0
    print(f"[{os.path.basename(path)}] tested {n} in {dt:.1f}s ({n/max(dt,1e-9):.0f}/s) hit={hit}", flush=True)
    return hit

if __name__ == '__main__':
    paths = sys.argv[1:] or [
        '/home/thinh/.local/share/seclists/Passwords/Common-Credentials/100k-most-used-passwords-NCSC.txt',
        '/home/thinh/.local/share/seclists/Passwords/scraped-JWT-secrets.txt',
        '/tmp/bb_custom.wl',
        '/tmp/bb_text.wl',
        '/home/thinh/.local/share/seclists/Passwords/darkc0de.txt',
        '/home/thinh/.local/share/seclists/Passwords/Leaked-Databases/000webhost.txt',
        '/home/thinh/.local/share/seclists/Passwords/Leaked-Databases/alleged-gmail-passwords.txt',
        '/home/thinh/.local/share/seclists/Passwords/openwall.net-all.txt',
        '/usr/share/dict/words',
    ]
    for p in paths:
        if not os.path.exists(p):
            print("missing", p); continue
        h = run(p)
        if h: break
