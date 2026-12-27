#!/usr/bin/env python3
"""Test whether query-string op-like params / form fields influence the validator."""
import sys, json, os, time, urllib.parse, urllib.request, urllib.error
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

def call(g, pt, query="", hdrs=None):
    g.seq += 1; seq = g.seq; iv = os.urandom(12)
    out = g.key.encrypt(iv, pt, g.aad(seq))
    env = {"sid": g.sid, "seq": seq, "iv": gw.b64e(iv), "ct": gw.b64e(out[:-16]), "tag": gw.b64e(out[-16:])}
    h = {"content-type": "application/json", "user-agent": gw.UA}
    if hdrs: h.update(hdrs)
    req = urllib.request.Request(gw.BASE + "/api/gateway" + query, data=json.dumps(env).encode(), method="POST", headers=h)
    try:
        with urllib.request.urlopen(req, timeout=20) as r: st = r.status; b = r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:120]
    if st != 200: return st, b[:120]
    return st, b[:60]

def main():
    g = gw.Gateway(); g.boot()
    cases = [
        ("ctl", b'{"args":{},"op":"status"}', "", None),
        ("q op=status pt archive", b'{"args":{},"op":"archive"}', "?op=status", None),
        ("q op=archive pt status", b'{"args":{},"op":"status"}', "?op=archive", None),
        ("q operation=status pt archive", b'{"args":{},"op":"archive"}', "?operation=status", None),
        ("q action=status pt archive", b'{"args":{},"op":"archive"}', "?action=status", None),
        ("q cmd=status pt archive", b'{"args":{},"op":"archive"}', "?cmd=status", None),
        ("q method=status pt archive", b'{"args":{},"op":"archive"}', "?method=status", None),
        ("q op=status pt ping", b'{"args":{},"op":"ping"}', "?op=status", None),
        ("hdr X-Op=status pt archive", b'{"args":{},"op":"archive"}', "", {"X-Op": "status", "X-Operation": "status", "X-Action": "status"}),
    ]
    for label, pt, q, h in cases:
        try:
            st, r = call(g, pt, q, h)
            print(f"{label:38s} {st} {r!r}", flush=True)
        except Exception as e:
            print(f"{label:38s} EXC {e!r}", flush=True)
        time.sleep(0.45)
    print("DONE", flush=True)

if __name__ == '__main__': main()
