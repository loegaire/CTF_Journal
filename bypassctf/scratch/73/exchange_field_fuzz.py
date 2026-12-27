#!/usr/bin/env python3
"""Fuzz /api/token/exchange JSON field names: {field: <valid guest token>} for candidate field names."""
import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

def main():
    cands = json.load(open('/home/thinh/ctf/bypassctf/scratch/73/exchange_field_cands.json'))
    st, hd, b = gw.http_post_json("/api/session", {})
    tok = json.loads(b)["guest_token"]
    print("fields:", len(cands), flush=True)
    time.sleep(0.7)
    hits = 0
    for i, f in enumerate(cands):
        st, hd, b = gw.http_post_json("/api/token/exchange", {f: tok})
        if not (st == 400 and b.strip() == b'{"error":"bad request"}'):
            hits += 1
            print("DIFF", f, "=>", st, b[:250], flush=True)
        time.sleep(0.5)
        if (i + 1) % 100 == 0:
            print("progress", i + 1, "hits", hits, flush=True)
    print("done hits", hits, flush=True)

if __name__ == '__main__':
    main()
