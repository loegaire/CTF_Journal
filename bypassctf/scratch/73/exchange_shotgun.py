#!/usr/bin/env python3
"""One-body field shotgun: send ALL candidate fields with a common value to see if
the handler needs several of them (or crashes on a type for the field it reads)."""
import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

def main():
    cands = json.load(open('/home/thinh/ctf/bypassctf/scratch/73/exchange_field_cands.json'))
    st, hd, b = gw.http_post_json("/api/session", {})
    tok = json.loads(b)["guest_token"]
    time.sleep(0.8)
    bodies = {
        "all_tok": {f: tok for f in cands},
        "all_int": {f: 12345 for f in cands},
        "all_dict": {f: {"a": 1} for f in cands},
        "all_list": {f: [1] for f in cands},
    }
    for tag, obj in bodies.items():
        st, hd, b = gw.http_post_json("/api/token/exchange", obj, timeout=30)
        print(tag, "nfields", len(obj), "=>", st, b[:300], flush=True)
        time.sleep(1.0)

if __name__ == '__main__':
    main()
