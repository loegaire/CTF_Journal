#!/usr/bin/env python3
"""Handshake with gw/v2 negotiation fields, then try gateway calls deriving key with
info blackbox:gw:v1|v2 and AAD v=1|2 to see if the server honored any v2 parameter."""
import sys, json, base64, os, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def main():
    st, hd, b = gw.http_post_json("/api/session", {})
    tok = json.loads(b)["guest_token"]
    priv = ec.generate_private_key(ec.SECP256R1())
    pub = priv.public_key().public_bytes(serialization.Encoding.X962,
                                         serialization.PublicFormat.UncompressedPoint)
    body = {"guest_token": tok, "client_pub": gw.b64e(pub),
            "transport": "gw/v2", "version": "gw/v2", "protocol": "gw/v2", "info": "blackbox:gw:v2",
            "cipher": "AES-256-GCM", "kdf": "HKDF-SHA256", "v": 2}
    st, hd, b = gw.http_post_json("/api/transport/handshake", body)
    print("HS", st, b[:200], flush=True)
    if st != 200:
        return
    j = json.loads(b)
    sp = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), base64.b64decode(j["server_pub"]))
    shared = priv.exchange(ec.ECDH(), sp)
    salt = base64.b64decode(j["salt"]); sid = j["sid"]
    time.sleep(0.5)
    seq = 0
    for info in [b"blackbox:gw:v1", b"blackbox:gw:v2"]:
        key = HKDF(algorithm=hashes.SHA256(), length=32, salt=salt, info=info).derive(shared)
        for v in [1, 2]:
            seq += 1
            iv = os.urandom(12)
            pt = b'{"op":"ping","args":{}}'
            aad = gw.cj({"seq": seq, "sid": sid, "v": v})
            out = AESGCM(key).encrypt(iv, pt, aad)
            env = {"sid": sid, "seq": seq, "iv": gw.b64e(iv), "ct": gw.b64e(out[:-16]), "tag": gw.b64e(out[-16:])}
            st2, hd2, b2 = gw.http_post_json("/api/gateway", env)
            print("info", info.decode(), "aad_v", v, "=>", st2, b2[:120], flush=True)
            time.sleep(0.6)
    print("DONE", flush=True)

if __name__ == '__main__':
    main()
