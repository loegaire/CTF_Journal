#!/usr/bin/env python3
"""Session-3: precipise gateway parse-differential behavior (raw-text validator vs json.loads runner)."""
import sys, json, os, base64, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

def call_pt(g, pt_bytes):
    g.seq += 1
    seq = g.seq
    iv = os.urandom(12)
    out = g.key.encrypt(iv, pt_bytes, g.aad(seq))
    env = {"sid": g.sid, "seq": seq, "iv": gw.b64e(iv),
           "ct": gw.b64e(out[:-16]), "tag": gw.b64e(out[-16:])}
    st, hd, body = g.gateway_raw(env)
    if st != 200:
        return {"_status": st, "_body": body.decode(errors="replace")[:300]}
    j = json.loads(body)
    if "error" in j:
        return {"_status": st, "_json": j}
    buf = base64.b64decode(j["ct"]) + base64.b64decode(j["tag"])
    pt2 = g.key.decrypt(base64.b64decode(j["iv"]), buf, g.aad(j["seq"]))
    return json.loads(pt2)

CASES = [
    (b'{"op":"status","args":{}}', "1 control status"),
    (b'{"op":"archive","args":{}}', "2 control unknown archive"),
    (b'{"op":"status","\\u006fp":"ping","args":{}}', "3 A(status)+escop ping"),
    (b'{"op":"status","\\u006fp":"archive","args":{}}', "4 A(status)+escop archive"),
    (b'{"\\u006fp":"status","args":{}}', "5 only escop status"),
    (b'{"\\u006fp":"archive","args":{}}', "6 only escop archive"),
    (b'{"\\u006fp":"ping","args":{}}', "7 only escop ping"),
    (b'{"args":{"op":"status"},"op":"archive"}', "8 nestedstatus first, top archive"),
    (b'{"op":"status","args":{"op":"archive"}}', "9 top status, nested archive"),
    (b'{"op":"stat\\u0075s","args":{}}', "10 escaped value char status"),
    (b'{"op":"status","args":{"op":"ping"}}', "11 top status, nested ping"),
    (b'{"op":"status","args":{},"op":"search","args":{"q":"cpu"}}', "12 dup op+args search"),
    (b'{"op":"status","args":{},"op":"status","op":"ping"}', "13 status,status,ping"),
    (b'{"op":"status","\\u006fp":"ping","\\u006fp":"archive","args":{}}', "14 esc ping then esc archive"),
    (b'{"op":"status","args":{},"op":"ping","\\u006fp":"archive"}', "15 ping then esc archive"),
    (b'{"op":" status","args":{}}', "16 leading-space op"),
    (b'{"op":"status\\u0000","args":{}}', "17 NUL suffix op"),
    (b'{"op":"status","args":{}} ', "18 trailing space after json"),
    (b'{"op":"status","args":{}}x', "19 trailing garbage"),
    (b'{"op":"status","args":{}}{"op":"ping"}', "20 two json docs"),
    (b'{"op": "status", "args": {}}', "21 spaces canonical"),
    (b'{"op":"status","args":{},"OP":"archive"}', "22 uppercase OP"),
    (b'{"OP":"archive","op":"status","args":{}}', "23 uppercase OP first"),
]

def main():
    g = gw.Gateway(); g.boot()
    print("sid:", g.sid, flush=True)
    for pt, label in CASES:
        try:
            r = call_pt(g, pt)
        except Exception as e:
            r = {"_exc": repr(e)[:200]}
        print(f"[{label}] {pt!r} => {json.dumps(r)[:300]}", flush=True)
        time.sleep(0.45)
    print("DONE", flush=True)

if __name__ == '__main__':
    main()
