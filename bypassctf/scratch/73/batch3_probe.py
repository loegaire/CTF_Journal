#!/usr/bin/env python3
"""Batch: exchange literal values, legacy/gw-v2 op names, duplicate-key controls."""
import sys, json, os, base64, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

def call_pt(g, pt_bytes):
    g.seq += 1
    seq = g.seq
    iv = os.urandom(12)
    out = g.key.encrypt(iv, pt_bytes, g.aad(seq))
    env = {"sid": g.sid, "seq": seq, "iv": gw.b64e(iv), "ct": gw.b64e(out[:-16]), "tag": gw.b64e(out[-16:])}
    st, hd, body = g.gateway_raw(env)
    if st != 200:
        return {"_status": st, "_body": body.decode(errors="replace")[:160]}
    j = json.loads(body)
    if "error" in j:
        return {"_status": st, "_json": j}
    buf = base64.b64decode(j["ct"]) + base64.b64decode(j["tag"])
    pt2 = g.key.decrypt(base64.b64decode(j["iv"]), buf, g.aad(j["seq"]))
    return json.loads(pt2)

def main():
    # Part 1: exchange literal guesses
    cases = [
        {"token": "operator"}, {"token": "oa"}, {"token": "guest"}, {"token": "admin"},
        {"code": "operator"}, {"code": "oa"}, {"code": "blackbox"}, {"access_code": "operator"},
        {"secret": "operator"}, {"key": "operator"}, {"guest_token": "operator"},
        {"guest_token": "oa"}, {"guest_token": "guest"}, {"typ": "operator", "secret": "operator"},
        {"typ": "operator", "token": "operator"}, {"typ": "operator", "code": "operator"},
        {"token": "operator", "scope": "operator"}, {"value": "operator"}, {"name": "operator"},
        {"username": "operator", "password": "operator"},
    ]
    for c in cases:
        st, hd, b = gw.http_post_json("/api/token/exchange", c)
        if not (st == 400 and b.strip() == b'{"error":"bad request"}'):
            print("DIFF EXCH", json.dumps(c), "=>", st, b[:250], flush=True)
        else:
            print("same", json.dumps(c)[:60], flush=True)
        time.sleep(0.9)

    # Part 2: gateway ops legacy/gw-v2 themed
    g = gw.Gateway(); g.boot()
    ops = ["legacy", "legacy_flag", "legacy_status", "legacy_access", "legacy_token",
           "legacy_operator", "old_flag", "v1", "v2", "gw_v1", "gw_v2", "gwv1", "gwv2",
           "gw/v1", "gw/v2", "transport", "handshake2", "session2", "exchange", "flags"]
    for op in ops:
        r = g.call(op, {})
        bad = isinstance(r, dict) and r.get("_status") == 400 and "bad envelope" in str(r.get("_body", ""))
        if not bad:
            print("DIFF OP", op, "=>", json.dumps(r)[:300], flush=True)
        time.sleep(0.7)
    print("ops done", flush=True)

    # Part 3: duplicate/escape controls
    for pt in [b'{"op":"status","args":{},"op":"status"}',
               b'{"op":"ping","args":{},"op":"status"}',
               b'{"op":"status","args":{},"args":{}}',
               b'{"op":"\\u0073tatus","args":{}}',
               b'{"op":"status","args":{"a":1,"a":2}}']:
        r = call_pt(g, pt)
        print("PT", pt, "=>", json.dumps(r)[:200], flush=True)
        time.sleep(0.7)
    print("DONE", flush=True)

if __name__ == '__main__':
    main()
