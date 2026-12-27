#!/usr/bin/env python3
"""Type-confusion oracle on /api/token/exchange: non-string values for candidate token fields.
If a field is read and used without isinstance guard, we get 500 instead of 400."""
import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

FIELDS = ["guest_token", "token", "access_token", "subject_token", "operator_token", "refresh_token",
          "id_token", "code", "jwt", "assertion", "credential", "ticket", "session_token", "bearer",
          "auth", "key", "api_key", "operator_access", "access", "secret", "exchange_token",
          "actor_token", "subject", "claims", "data", "payload", "credential_token", "signed_token"]

def main():
    n = 0
    for f in FIELDS:
        for val in (123, ["x"], {"a": 1}, None):
            st, hd, b = gw.http_post_json("/api/token/exchange", {f: val})
            n += 1
            if st != 400 or b.strip() != b'{"error":"bad request"}':
                print("DIFF", f, repr(val), "=>", st, b[:200], flush=True)
            time.sleep(0.55)
    print("done n", n, flush=True)

if __name__ == '__main__':
    main()
