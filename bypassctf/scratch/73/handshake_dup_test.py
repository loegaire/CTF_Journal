#!/usr/bin/env python3
"""Does handshake use a raw-text first-match scan for guest_token (like the gateway op scan)?
Test duplicate guest_token keys: raw-first vs json-last-wins give opposite results."""
import sys, json, time, base64
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization

def mkpub():
    priv = ec.generate_private_key(ec.SECP256R1())
    return base64.b64encode(priv.public_key().public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)).decode()

def main():
    st, hd, b = gw.http_post_json("/api/session", {}); tok = json.loads(b)["guest_token"]
    time.sleep(0.8)
    raw_valid_first = ('{"guest_token":' + json.dumps(tok) + ',"guest_token":"garbage","client_pub":' + json.dumps(mkpub()) + '}').encode()
    raw_garbage_first = ('{"guest_token":"garbage","guest_token":' + json.dumps(tok) + ',"client_pub":' + json.dumps(mkpub()) + '}').encode()
    for tag, raw in [("valid_first_garbage_last", raw_valid_first), ("garbage_first_valid_last", raw_garbage_first)]:
        import urllib.request, urllib.error
        r = urllib.request.Request(gw.BASE + "/api/transport/handshake", data=raw, method="POST",
                                   headers={"content-type": "application/json", "user-agent": gw.UA})
        try:
            with urllib.request.urlopen(r, timeout=15) as resp: st, b = resp.status, resp.read()
        except urllib.error.HTTPError as e: st, b = e.code, e.read()
        print(tag, "=>", st, b[:100], flush=True)
        time.sleep(0.8)
    print("DONE", flush=True)

if __name__ == '__main__':
    main()
