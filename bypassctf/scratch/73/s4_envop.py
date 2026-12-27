#!/usr/bin/env python3
"""Test whether envelope-level op-like fields are consulted by a validator."""
import sys, json, os, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

def call_env(g, pt, extra):
    g.seq += 1; seq = g.seq; iv = os.urandom(12)
    out = g.key.encrypt(iv, pt, g.aad(seq))
    env = {"sid": g.sid, "seq": seq, "iv": gw.b64e(iv), "ct": gw.b64e(out[:-16]), "tag": gw.b64e(out[-16:])}
    env.update(extra)
    st, hd, body = g.gateway_raw(env)
    if st != 200: return st, body[:120]
    j = json.loads(body)
    if "error" in j: return st, json.dumps(j).encode()
    buf = gw.b64d(j["ct"]) + gw.b64d(j["tag"])
    return st, g.key.decrypt(gw.b64d(j["iv"]), buf, g.aad(j["seq"]))

def main():
    g = gw.Gateway(); g.boot()
    cases = [
        ("ctl status", b'{"args":{},"op":"status"}', {}),
        ("env op=status pt archive", b'{"args":{},"op":"archive"}', {"op": "status"}),
        ("env op=archive pt status", b'{"args":{},"op":"status"}', {"op": "archive"}),
        ("env op=status pt ping", b'{"args":{},"op":"ping"}', {"op": "status"}),
        ("env operation=status pt archive", b'{"args":{},"op":"archive"}', {"operation": "status"}),
        ("env action=status pt archive", b'{"args":{},"op":"archive"}', {"action": "status"}),
        ("env method=status pt archive", b'{"args":{},"op":"archive"}', {"method": "status"}),
        ("env cmd=status pt archive", b'{"args":{},"op":"archive"}', {"cmd": "status"}),
        ("env op_name=status pt archive", b'{"args":{},"op":"archive"}', {"op_name": "status"}),
        ("env op=status pt archive dup", b'{"args":{},"op":"archive","\\u006fp":"archive"}', {"op": "status"}),
        ("env op=ping pt status", b'{"args":{},"op":"status"}', {"op": "ping"}),
        ("env type=status pt archive", b'{"args":{},"op":"archive"}', {"type": "status"}),
    ]
    for label, pt, extra in cases:
        try:
            st, r = call_env(g, pt, extra)
            print(f"{label:38s} {st} {r[:160]!r}", flush=True)
        except Exception as e:
            print(f"{label:38s} EXC {e!r}", flush=True)
        time.sleep(0.45)
    print("DONE", flush=True)

if __name__ == '__main__': main()
