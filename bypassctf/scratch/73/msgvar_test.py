#!/usr/bin/env python3
"""Test HMAC-SHA256 with alternate message serializations + dictionary keys."""
import sys, json, base64, hashlib, hmac, time, os

TOK = "eyJ0eXAiOiJndWVzdCIsInN1YiI6Imd1ZXN0LTYzZDhiYTI0IiwiaWF0IjoxNzk4MzIyNTMyfQ.fJqRYQ43DwKJdygCfh7iKkKEkf2oXvBVtB_8LE0px5o"
P64, S64 = TOK.split(".")
P = base64.urlsafe_b64decode(P64 + "==")
SIG = base64.urlsafe_b64decode(S64 + "==")
claims = json.loads(P)
sub = claims["sub"]; iat = claims["iat"]; typ = claims["typ"]

MSGS = {
    "P": P,
    "b64": P64.encode(),
    "b64pad": (P64 + "==").encode(),
    "json_spaces": json.dumps(claims).encode(),
    "sorted_compact": json.dumps(claims, sort_keys=True, separators=(",", ":")).encode(),
    "sorted_spaces": json.dumps(claims, sort_keys=True).encode(),
    "colon": f"{typ}:{sub}:{iat}".encode(),
    "dot": f"{typ}.{sub}.{iat}".encode(),
    "pipe": f"{typ}|{sub}|{iat}".encode(),
    "space": f"{typ} {sub} {iat}".encode(),
    "sub_iat": f"{sub}:{iat}".encode(),
    "json_newline": (json.dumps(claims, separators=(",", ":")) + "\n").encode(),
    "b64_newline": (P64 + "\n").encode(),
    "sub": sub.encode(),
    "iat_str": str(iat).encode(),
}

def check_word(w):
    ks = [w]
    h = hashlib.sha256(w).digest(); ks.append(h); ks.append(h.hex().encode())
    for k in ks:
        for mn, m in MSGS.items():
            if hmac.digest(k, m, 'sha256') == SIG:
                return ("hmac", k[:40], mn)
            if hashlib.sha256(k + m).digest() == SIG:
                return ("k+m", k[:40], mn)
            if hashlib.sha256(m + k).digest() == SIG:
                return ("m+k", k[:40], mn)
    return None

def run(path):
    n=0; t0=time.time()
    with open(path,'rb') as f:
        for line in f:
            w=line.rstrip(b'\r\n')
            if not w or len(w)>128: continue
            n+=1
            r=check_word(w)
            if r: print("HIT", path, w, r, flush=True); return r
    dt=time.time()-t0
    print(f"[{os.path.basename(path)}] {n} in {dt:.1f}s ({n/max(dt,1e-9):.0f}/s) no hit", flush=True)
    return None

if __name__ == '__main__':
    for p in sys.argv[1:] or [
        '/home/thinh/.local/share/seclists/Passwords/Common-Credentials/100k-most-used-passwords-NCSC.txt',
        '/home/thinh/.local/share/seclists/Passwords/scraped-JWT-secrets.txt',
        '/tmp/bb_custom.wl']:
        if os.path.exists(p):
            if run(p): break
