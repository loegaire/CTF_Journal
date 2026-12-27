#!/usr/bin/env python3
"""Quick gateway probes: duplicate-key plaintext JSON, args/op type confusion, op whitespace."""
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
    g = gw.Gateway(); g.boot()
    cases = [
        b'{"op":"status","args":{},"op":"archive"}',
        b'{"op":"archive","args":{},"op":"status"}',
        b'{"op":"status","args":{"op":"archive"}}',
        b'{"op":"archive","args":{},"op":"archive","op":"status"}',
        b'{"args":{},"op":"status","op":"read"}',
        b'{"op":"status","args":{},"OP":"archive"}',
        b'{"op":"status","args":{},"op ":"archive"}',
        b'{"op":"status","args":{}," operation":"archive"}',
        b'{"\\u006fp":"archive","args":{}}',
        b'{"op":"archive","args":{},"op":"\\u0073tatus"}',
        b'{"op":"status","args":{}}',
        b'{"op":"status ","args":{}}',
        b'{"op":" status","args":{}}',
        b'{"op":"status\\n","args":{}}',
        b'{"op":"STATUS","args":{}}',
        b'{"op":["status"],"args":{}}',
        b'{"op":123,"args":{}}',
        b'{"op":null,"args":{}}',
        b'{"op":"status","args":null}',
        b'{"op":"status","args":"x"}',
        b'{"op":"status","args":[1,2]}',
        b'{"op":"status"}',
        b'{"args":{}}',
        b'{}',
    ]
    for pt in cases:
        try:
            r = call_pt(g, pt)
        except Exception as e:
            r = {"_exc": str(e)[:100]}
        s = json.dumps(r)
        print(pt, "=>", s[:220], flush=True)
        time.sleep(0.7)
    print("DONE", flush=True)

if __name__ == '__main__':
    main()
