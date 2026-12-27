#!/usr/bin/env python3
"""Discriminate how the gateway validates op from raw plaintext vs parsed JSON."""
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
        return {"_status": st, "_body": body.decode(errors="replace")[:200]}
    j = json.loads(body)
    if "error" in j:
        return {"_status": st, "_json": j}
    buf = base64.b64decode(j["ct"]) + base64.b64decode(j["tag"])
    pt2 = g.key.decrypt(base64.b64decode(j["iv"]), buf, g.aad(j["seq"]))
    return json.loads(pt2)

def main():
    g = gw.Gateway(); g.boot()
    cases = [
        (b'{"op":"status","args":{}}', "control"),
        (b'{"op":"status","args":{},"op":["x"]}', "second op list"),
        (b'{"op":"status","args":{},"op":{"a":1}}', "second op dict"),
        (b'{"op":"status","args":{},"op":123}', "second op int"),
        (b'{"op": "status","args":{}}', "space after colon"),
        (b'{"op":"status", "args":{}}', "space after comma"),
        (b'{"op":"st\\u0061tus","args":{}}', "escaped op a"),
        (b'{"op":"status","args":{"x":"\\u0041"}}', "escaped arg value"),
        (b'{"args":{"op":"status"},"op":"ping"}', "nested status, top ping"),
        (b'{"args":{"op":"archive"},"op":"status"}', "nested archive, top status"),
        (b'{"args":{"op":"status"},"op":"archive"}', "nested status, top archive"),
        (b'{"args":{"op":"status"},"op":"search","q":"cpu"}', "nested status, top search"),
    ]
    for pt, label in cases:
        try:
            r = call_pt(g, pt)
        except Exception as e:
            r = {"_exc": str(e)[:100]}
        print(f"[{label}] {pt} => {json.dumps(r)[:260]}", flush=True)
        time.sleep(0.8)
    print("DONE", flush=True)

if __name__ == '__main__':
    main()
