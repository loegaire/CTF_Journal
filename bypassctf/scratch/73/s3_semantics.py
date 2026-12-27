#!/usr/bin/env python3
"""Session-3: handler error semantics + validator regex details."""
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
        return {"_status": st, "_body": body.decode(errors="replace")[:200]}
    j = json.loads(body)
    if "error" in j:
        return {"_status": st, "_json": j}
    buf = base64.b64decode(j["ct"]) + base64.b64decode(j["tag"])
    pt2 = g.key.decrypt(base64.b64decode(j["iv"]), buf, g.aad(j["seq"]))
    return json.loads(pt2)

CASES = [
    (b'{"op":"search","args":{}}', "search args {}"),
    (b'{"op":"search","args":null}', "search args null"),
    (b'{"op":"search","args":"cpu"}', "search args str"),
    (b'{"op":"search","args":[]}', "search args list"),
    (b'{"op":"search","args":{"q":123}}', "search q int"),
    (b'{"op":"search","args":{"q":null}}', "search q null"),
    (b'{"op":"ping","args":null}', "ping args null"),
    (b'{"op":"ping","args":"x"}', "ping args str"),
    (b'{"op":"status","args":null}', "status args null"),
    (b'{"op":"status","args":"x"}', "status args str"),
    (b'{"op":"status","args":[]}', "status args list"),
    # validator regex whitespace details
    (b'{"op"\t:\t"status","args":{}}', "tabs around colon"),
    (b'{"op"\n:\n"status","args":{}}', "newlines around colon"),
    (b'{"op" : "status", "args":{}}', "spaces around colon"),
    (b'{"op":"status"  ,"args":{}}', "spaces before comma"),
    # validator first match inside escaped string? construct raw containing "op":"status" inside a string is impossible without backslashes;
    # but keys/values can contain literal quote? no. Try a string whose value literally has escaped quote sequence.
    (b'{"op":"archive","args":{"x":"\\\\"op\\\\":\\\\"status\\\\""}}', "escaped op sequence in arg str"),
    # unknown op again for timing/comparison
    (b'{"op":"archive","args":{}}', "unknown archive"),
    # NUL suffix retry
    (b'{"op":"status\\u0000","args":{}}', "NUL suffix op"),
    (b'{"op":"status\\n","args":{}}', "newline suffix op"),
    (b'{"op":"status","args":{},"op":"status\\u0000"}', "first allowed, last NUL suffix"),
]

def main():
    g = gw.Gateway(); g.boot()
    print("sid:", g.sid, flush=True)
    for pt, label in CASES:
        try:
            r = call_pt(g, pt)
        except Exception as e:
            r = {"_exc": repr(e)[:160]}
        print(f"[{label}] => {json.dumps(r)[:260]}", flush=True)
        time.sleep(0.6)
    print("DONE", flush=True)

if __name__ == '__main__':
    main()
