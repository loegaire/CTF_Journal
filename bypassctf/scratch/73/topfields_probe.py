#!/usr/bin/env python3
"""Probe top-level plaintext override fields on the allowed status op:
do plaintext-level role/claims/channel fields change status.channel or behavior?"""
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
    if "error" in j: return {"_status": st, "_json": j}
    buf = base64.b64decode(j["ct"]) + base64.b64decode(j["tag"])
    return json.loads(g.key.decrypt(base64.b64decode(j["iv"]), buf, g.aad(j["seq"])))

def main():
    g = gw.Gateway(); g.boot()
    base = call_pt(g, b'{"op":"status","args":{}}')
    print("baseline channel:", base.get("channel"), flush=True)
    time.sleep(0.6)
    cases = [
        {"role": "operator"}, {"typ": "operator"}, {"type": "operator"}, {"as": "operator"},
        {"channel": "oa"}, {"access": "oa"}, {"level": "oa"}, {"scope": "operator"},
        {"operator": True}, {"claims": {"typ": "operator"}}, {"claims": {"role": "operator"}},
        {"user": "operator"}, {"sub": "operator"}, {"auth": {"role": "operator"}},
        {"session": {"role": "operator"}}, {"role": "operator", "channel": "oa", "scope": "operator",
         "access": "oa", "level": "oa", "typ": "operator"},
    ]
    for c in cases:
        pt = dict(c); pt["op"] = "status"; pt["args"] = {}
        r = call_pt(g, json.dumps(pt, separators=(",", ":")).encode())
        ch = r.get("channel") if isinstance(r, dict) else None
        if ch != "ga" or not isinstance(r, dict) or "legacy_flag" not in r:
            print("DIFF", json.dumps(c), "=>", json.dumps(r)[:300], flush=True)
        else:
            print("same", json.dumps(c)[:70], flush=True)
        time.sleep(0.7)
    print("DONE", flush=True)

if __name__ == '__main__':
    main()
