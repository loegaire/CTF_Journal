#!/usr/bin/env python3
"""Third-pass probe of /api/token/exchange: cross token-key x scope-field; client_pub;
and subpath routes under /api/token/exchange/."""
import sys, json, time, urllib.request, urllib.error, base64
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization

def req(method, path, obj=None, headers=None):
    h = {"user-agent": gw.UA}
    data = None
    if obj is not None:
        data = json.dumps(obj).encode(); h["content-type"] = "application/json"
    if headers: h.update(headers)
    r = urllib.request.Request(gw.BASE + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()

def check(tag, st, b):
    if not (st == 400 and b.strip() == b'{"error":"bad request"}'):
        print("DIFF", tag, "=>", st, b[:400], flush=True)
        return True
    return False

def main():
    st, hd, b = req("POST", "/api/session", {})
    tok = json.loads(b)["guest_token"]
    priv = ec.generate_private_key(ec.SECP256R1())
    cpub = base64.b64encode(priv.public_key().public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)).decode()
    print("tok", tok[:40], "cpub", cpub[:24], flush=True)
    time.sleep(1.0)

    n = 0; diffs = 0
    token_keys = ["token", "guest_token", "access_token", "subject_token", "refresh_token",
                  "id_token", "operator_token", "jwt", "assertion", "credential", "code", "ticket",
                  "session_token", "bearer", "auth", "guest", "api_key", "key", "token_type", "tokenType"]
    for k in token_keys:
        st, hd, b = req("POST", "/api/token/exchange", {k: tok, "scope": "operator"})
        n += 1; diffs += check("A " + k, st, b); time.sleep(1.0)

    fields = ["scope", "audience", "aud", "resource", "role", "typ", "type", "token_type",
              "requested_token_type", "target", "channel", "level", "access", "as",
              "requested_role", "requested_type", "grant_type", "operator", "op", "want", "mode",
              "client_pub", "pub", "subject_token_type", "actor_token"]
    for f in fields:
        val = "operator"
        st, hd, b = req("POST", "/api/token/exchange", {"token": tok, f: val})
        n += 1; diffs += check("B token+" + f, st, b); time.sleep(1.0)

    for obj in [{"guest_token": tok, "client_pub": cpub},
                {"token": tok, "client_pub": cpub},
                {"token": tok, "scope": "operator", "client_pub": cpub},
                {"guest_token": tok, "scope": "operator", "client_pub": cpub},
                {"guest_token": tok, "audience": "operator", "client_pub": cpub}]:
        st, hd, b = req("POST", "/api/token/exchange", obj)
        n += 1; diffs += check("C " + json.dumps(obj)[:60], st, b); time.sleep(1.0)

    # subpaths
    for sub in ["operator", "guest", "oa", "ops", "admin", "v2", "gw/v2", "exchange", "token",
                "refresh", "verify", "redeem", "grant"]:
        p = "/api/token/exchange/" + sub
        st, hd, b = req("GET", p)
        n += 1
        if st != 404 or b.strip() != b'{"error":"not found"}':
            print("SUB GET", p, "=>", st, b[:200], flush=True); diffs += 1
        time.sleep(0.7)
        st, hd, b = req("POST", p, {})
        n += 1
        if st != 404 or b.strip() != b'{"error":"not found"}':
            print("SUB POST", p, "=>", st, b[:200], flush=True); diffs += 1
        time.sleep(0.7)

    print("DONE n=", n, "diffs=", diffs, flush=True)

if __name__ == '__main__':
    main()
