#!/usr/bin/env python3
"""Probe /api/token/exchange with handshake session artifacts (sid, key, shared secret)."""
import sys, json, time, base64, os
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def main():
    # fresh guest token
    st, hd, b = gw.http_post_json("/api/session", {})
    tok = json.loads(b)["guest_token"]
    priv = ec.generate_private_key(ec.SECP256R1())
    pub = priv.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    st, hd, b = gw.http_post_json("/api/transport/handshake",
                                  {"guest_token": tok, "client_pub": base64.b64encode(pub).decode()})
    hs = json.loads(b)
    sp = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), base64.b64decode(hs["server_pub"]))
    shared = priv.exchange(ec.ECDH(), sp)
    key = HKDF(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode(hs["salt"]), info=b"blackbox:gw:v1").derive(shared)
    sid = hs["sid"]
    b64key = base64.b64encode(key).decode(); hexkey = key.hex()
    b64shared = base64.b64encode(shared).decode(); hexshared = shared.hex()
    print("sid", sid, flush=True)
    time.sleep(0.8)

    cases = [
        {"sid": sid, "key": b64key}, {"sid": sid, "key": hexkey},
        {"sid": sid, "session_key": b64key}, {"sid": sid, "session_key": hexkey},
        {"sid": sid, "secret": b64key}, {"sid": sid, "secret": hexkey},
        {"sid": sid, "shared_secret": b64shared}, {"sid": sid, "shared_secret": hexshared},
        {"sid": sid, "session": b64key}, {"sid": sid, "proof": b64key},
        {"sid": sid, "server_pub": hs["server_pub"], "salt": hs["salt"],
         "client_pub": base64.b64encode(pub).decode()},
        {"sid": sid, "salt": hs["salt"], "server_pub": hs["server_pub"]},
        {"sid": sid, "guest_token": tok, "key": b64key},
    ]
    n = 0
    for c in cases:
        st, hd, b = gw.http_post_json("/api/token/exchange", c)
        n += 1
        if not (st == 400 and b.strip() == b'{"error":"bad request"}'):
            print("DIFF", json.dumps(c)[:120], "=>", st, b[:300], flush=True)
        else:
            print("same", json.dumps(c)[:80], flush=True)
        time.sleep(0.8)
    print("DONE n", n, flush=True)

if __name__ == '__main__':
    main()
