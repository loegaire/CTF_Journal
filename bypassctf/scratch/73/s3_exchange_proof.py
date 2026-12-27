#!/usr/bin/env python3
"""Session-3: /api/token/exchange with proof/sig/hmac/challenge fields and session-derived proof values."""
import sys, json, base64, hmac, hashlib, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

def main():
    st, hd, b = gw.http_post_json("/api/session", {})
    tok = json.loads(b)["guest_token"]
    priv = ec.generate_private_key(ec.SECP256R1())
    pub = priv.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    st, hd, b = gw.http_post_json("/api/transport/handshake",
                                  {"guest_token": tok, "client_pub": base64.b64encode(pub).decode()})
    hs = json.loads(b)
    sp = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), base64.b64decode(hs["server_pub"]))
    shared = priv.exchange(ec.ECDH(), sp)
    key = HKDF(algorithm=hashes.SHA256(), length=32, salt=base64.b64decode(hs["salt"]), info=gw.INFO).derive(shared)
    sid = hs["sid"]
    b64 = lambda x: base64.b64encode(x).decode()
    h = lambda k, m: hmac.new(k, m, hashlib.sha256).digest()
    proofs = {
        "tok": tok, "sid": sid, "key_b64": b64(key), "key_hex": key.hex(),
        "shared_b64": b64(shared), "shared_hex": shared.hex(),
        "spub": hs["server_pub"], "salt": hs["salt"],
        "hmac_key_tok": b64(h(key, tok.encode())), "hmac_key_sid": b64(h(key, sid.encode())),
        "hmac_shared_tok": b64(h(shared, tok.encode())), "hmac_shared_sid": b64(h(shared, sid.encode())),
        "hmac_key_operator": b64(h(key, b"operator")), "hmac_key_opaccess": b64(h(key, b"operator_access")),
        "sha256_tok": hashlib.sha256(tok.encode()).hexdigest(), "sha256_sid": hashlib.sha256(sid.encode()).hexdigest(),
        "tok_sig": tok.split(".")[1],
    }
    fields = ["proof", "sig", "signature", "hmac", "mac", "digest", "message", "challenge", "nonce",
              "ciphertext", "envelope", "verifier", "attestation"]
    n = 0; diffs = 0
    for f in fields:
        for pname, val in proofs.items():
            for body in ({"guest_token": tok, f: val}, {f: val}):
                st, hd, b = gw.http_post_json("/api/token/exchange", body)
                n += 1
                if not (st == 400 and b.strip() == b'{"error":"bad request"}'):
                    diffs += 1
                    print("DIFF", f, pname, "with_tok" if "guest_token" in body else "alone", "=>", st, b[:250], flush=True)
                time.sleep(0.35)
        print("done field", f, "n", n, "diffs", diffs, flush=True)
    print("DONE n", n, "diffs", diffs, flush=True)

if __name__ == '__main__':
    main()
