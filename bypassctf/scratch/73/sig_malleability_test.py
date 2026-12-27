#!/usr/bin/env python3
"""Test signature comparison bugs: truncated prefixes, appended suffixes, leading zeros."""
import sys, json, base64, time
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

def main():
    tok = open('/home/thinh/ctf/bypassctf/scratch/73/fresh_tok.txt').read().strip()
    P64, S64 = tok.split('.')
    S = base64.urlsafe_b64decode(S64 + '==')
    cases = {"baseline": tok}
    for k in [31, 30, 24, 16, 8, 4, 1]:
        cases[f"prefix{k}"] = P64 + "." + b64u(S[:k])
    for n in [1, 16, 32]:
        cases[f"suffix{n}"] = P64 + "." + b64u(S + b"\x00" * n)
    cases["leadzero1"] = P64 + "." + b64u(b"\x00" + S)
    cases["dup"] = P64 + "." + b64u(S + S)
    cases["flipfirst"] = P64 + "." + b64u(bytes([S[0] ^ 1]) + S[1:])
    n = 0
    for tag, t in cases.items():
        st, hd, b = hs(t)
        n += 1
        print(tag, "=>", st, b[:80], flush=True)
        if st == 200 and tag != "baseline":
            print("HIT!!!", tag, t, flush=True)
        time.sleep(0.6)
    print("DONE n", n, flush=True)

if __name__ == '__main__':
    main()
