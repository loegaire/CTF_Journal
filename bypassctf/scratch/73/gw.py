#!/usr/bin/env python3
"""Blackbox gw/v1 transport client (mirrors /assets/worker.min.js)."""
import base64, json, time, sys
import urllib.request, urllib.error
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

BASE = "http://20.207.193.56:8080"
G = "/api"
INFO = b"blackbox:gw:v1"
UA = "blackbox-client/1.4.2"

def b64e(b: bytes) -> str:
    return base64.b64encode(b).decode()

def b64d(s: str) -> bytes:
    return base64.b64decode(s)

def http_post_json(path, obj, timeout=25):
    data = json.dumps(obj).encode()
    req = urllib.request.Request(BASE + path, data=data, method="POST",
                                 headers={"content-type": "application/json",
                                          "user-agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            return r.status, dict(r.headers), body
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()

def http_get(path, timeout=25):
    req = urllib.request.Request(BASE + path, headers={"user-agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()

def cj(o):
    """canonical json: sorted keys, no spaces; recursive for nested dicts."""
    def enc(v):
        if isinstance(v, dict):
            return "{" + ",".join(json.dumps(k) + ":" + enc(v[k]) for k in sorted(v)) + "}"
        return json.dumps(v, separators=(",", ":"))
    return enc(o).encode()

class Gateway:
    def __init__(self):
        self.token = None
        self.sid = None
        self.seq = 0
        self.key = None
        self.handshake_raw = None

    def session(self):
        st, hd, body = http_post_json(G + "/session", {})
        if st != 200:
            raise RuntimeError(f"session {st}: {body[:300]!r}")
        j = json.loads(body)
        self.token = j["guest_token"]
        return j

    def handshake(self, token=None):
        tok = token or self.token
        priv = ec.generate_private_key(ec.SECP256R1())
        pub = priv.public_key().public_bytes(
            serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
        st, hd, body = http_post_json(G + "/transport/handshake",
                                      {"guest_token": tok, "client_pub": b64e(pub)})
        self.handshake_raw = (st, hd, body)
        if st != 200:
            raise RuntimeError(f"handshake {st}: {body[:500]!r}")
        j = json.loads(body)
        server_pub_bytes = b64d(j["server_pub"])
        sp = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), server_pub_bytes)
        shared = priv.exchange(ec.ECDH(), sp)  # 32-byte x coordinate
        salt = b64d(j["salt"])
        hk = HKDF(algorithm=hashes.SHA256(), length=32, salt=salt, info=INFO)
        key = hk.derive(shared)
        self.key = AESGCM(key)
        self.sid = j["sid"]
        self.seq = 0
        self.priv = priv
        self.server_pub = sp
        return j

    def aad(self, seq, sid=None):
        return cj({"seq": seq, "sid": sid if sid is not None else self.sid, "v": 1})

    def encrypt_env(self, op, args=None, seq=None, sid=None, key=None):
        if seq is None:
            self.seq += 1
            seq = self.seq
        k = key or self.key
        sid = sid if sid is not None else self.sid
        iv = __import__("os").urandom(12)
        pt = cj({"op": op, "args": args or {}})
        out = k.encrypt(iv, pt, self.aad(seq, sid))
        ct, tag = out[:-16], out[-16:]
        return {"sid": sid, "seq": seq, "iv": b64e(iv), "ct": b64e(ct), "tag": b64e(tag)}, pt, iv

    def gateway_raw(self, env):
        return http_post_json(G + "/gateway", env)

    def call(self, op, args=None, **kw):
        env, pt, iv = self.encrypt_env(op, args, **kw)
        st, hd, body = self.gateway_raw(env)
        if st != 200:
            return {"_status": st, "_body": body.decode(errors="replace")[:1000]}
        try:
            j = json.loads(body)
        except Exception:
            return {"_status": st, "_body": body.decode(errors="replace")[:1000]}
        if "error" in j:
            return {"_status": st, "_json": j}
        buf = b64d(j["ct"]) + b64d(j["tag"])
        pt2 = self.key.decrypt(b64d(j["iv"]), buf, self.aad(j["seq"]))
        return json.loads(pt2)

    def boot(self):
        self.session()
        j = self.handshake()
        return j

if __name__ == "__main__":
    gw = Gateway()
    j = gw.session()
    print("session:", json.dumps(j)[:300])
    # decode token parts
    parts = gw.token.split(".")
    for i, p in enumerate(parts):
        try:
            print(f"token part {i}:", b64d(p + "=" * (-len(p) % 4)))
        except Exception as e:
            print(f"token part {i}: <{len(p)} chars>")
    hs = gw.handshake()
    print("handshake:", json.dumps(hs)[:800])
    print("sid:", gw.sid)
    print("status:", json.dumps(gw.call("status", {}))[:2000])
    print("ping:", json.dumps(gw.call("ping", {})))
