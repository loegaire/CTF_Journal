#!/usr/bin/env python3
"""Exchange: try benign/guest/read-only values for candidate privilege fields with valid guest token.
If a validator requires the field to be benign (and the runner is the differential), this finds it."""
import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

FIELDS = ["scope","role","channel","access","level","mode","typ","type","as","kind","class",
 "tier","privilege","requested","request","requested_role","requested_type","requested_scope",
 "requested_access","target_role","target","audience","aud","grant","grant_type","subject",
 "subject_type","subject_token_type","requested_token_type","purpose","reason","intent","action",
 "op","operation","permission","permissions","capability","clearance","access_level","level_of_access"]
VALUES = ["guest","ga","read","readonly","read-only","read_only","ro","viewer","user","basic",
 "default","standard","normal","low","status","search","ping","none","0","false"]
def main():
    st, hd, b = gw.http_post_json("/api/session", {}); tok = json.loads(b)["guest_token"]
    time.sleep(0.6)
    n=0; hits=0
    for f in FIELDS:
        for v in VALUES:
            body = {"guest_token": tok, "token": tok, "access_token": tok, f: v}
            try:
                st, hd, b = gw.http_post_json("/api/token/exchange", body)
            except Exception as e:
                print("EXC", f, v, repr(e)[:50], flush=True); time.sleep(1.0); continue
            n+=1
            if not (st == 400 and b.strip() == b'{"error":"bad request"}'):
                hits+=1; print("DIFF", f, v, "=>", st, b[:300], flush=True)
            time.sleep(0.4)
        if n % 100 < len(VALUES):
            print("progress", n, "hits", hits, flush=True)
    print("DONE", n, "hits", hits, flush=True)
if __name__ == '__main__': main()
