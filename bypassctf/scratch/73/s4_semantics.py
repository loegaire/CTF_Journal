#!/usr/bin/env python3
"""Decisive re-tests of validator/runner op semantics on raw plaintexts."""
import sys, json, os, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

def call_raw(g, pt_bytes):
    g.seq += 1; seq = g.seq; iv = os.urandom(12)
    out = g.key.encrypt(iv, pt_bytes, g.aad(seq))
    env = {"sid": g.sid, "seq": seq, "iv": gw.b64e(iv), "ct": gw.b64e(out[:-16]), "tag": gw.b64e(out[-16:])}
    st, hd, body = g.gateway_raw(env)
    return st, body

TESTS = [
 ("A status+archive plain", b'{"op":"status","op":"archive","args":{}}'),
 ("B status+esc archive", b'{"op":"status","\\u006fp":"archive","args":{}}'),
 ("C status+esc ping", b'{"op":"status","\\u006fp":"ping","args":{}}'),
 ("D archive alone", b'{"op":"archive","args":{}}'),
 ("E archive-first status-last (nested)", b'{"args":{"op":"archive"},"op":"status"}'),
 ("F status-first nested archive-later", b'{"op":"status","args":{"op":"archive"}}'),
 ("G archive-first + status parsed-last", b'{"op":"archive","args":{},"op":"status"}'),
 ("H status escaped-first + archive parsed", b'{"\\u006fp":"status","op":"archive","args":{}}'),
 ("I esc-arch first then status literal", b'{"op":"status","\\u006fp":"archive","args":{},"op":"status"}'),
 ("J dup op ping/status", b'{"op":"ping","op":"status","args":{}}'),
 ("K op space colon", b'{"op" : "status", "op":"archive", "args":{}}'),
 ("L op newline", b'{"op":\n"status","\\u006fp":"ping","args":{}}'),
 ("M upper Op key", b'{"OP":"status","\\u006fp":"ping","args":{}}'),
 ("N op value with escaped slash", b'{"op":"stat\\u0075s","\\u006fp":"ping","args":{}}'),
 ("O op status then op ping both literal", b'{"op":"status","op":"ping","args":{}}'),
 ("P args then op=status escaped", b'{"args":{},"\\u006fp":"status","op":"ping"}'),
]

def main():
    g = gw.Gateway(); g.boot()
    for name, pt in TESTS:
        try:
            st, body = call_raw(g, pt)
            print(f"{name:42s} {st} {body[:160].decode(errors='replace')}", flush=True)
        except Exception as e:
            print(f"{name:42s} EXC {e!r}", flush=True)
        time.sleep(0.4)

if __name__ == '__main__': main()
