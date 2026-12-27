#!/usr/bin/env python3
"""Shotgun status/debug/rules-derived constants into exchange code-ish fields + guest_token."""
import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

FIELDS = ["code","access_code","operator_code","passcode","ticket","invite","review_code",
          "incident_code","secret","key","pin","token_code","grant_code","exchange_code",
          "access_key","invite_code","activation_code","operator_key","operator_access",
          "operator_secret","review_token","incident_token","review_id","incident_id","case_id",
          "ticket_id","promo_code","redeem_code","auth_code","verification_code"]
VALUES = ["48213","1.4.2","a1b2c3","bypass{status_legacy_not_the_flag}","status_legacy_not_the_flag",
          "telemetry-rules/v3","2026-11-02","2026-12-07","126","ga","oa","northwind","gw/v1","gw/v2",
          "blackbox-gw/1.4.2","blackbox-telemetry-gateway","tele-a1","tele-b2","tele-c3",
          "operator-access","operator_access","incident-review","incident_review","read-only",
          "readonly","read_only","legacy","archive","telemetry-archive","telemetry_archive"]

def main():
    st, hd, b = gw.http_post_json("/api/session", {})
    tok = json.loads(b)["guest_token"]
    time.sleep(1.0)
    hits = 0
    for v in VALUES:
        body = {"guest_token": tok}
        for f in FIELDS: body[f] = v
        st, hd, b = gw.http_post_json("/api/token/exchange", body)
        if not (st == 400 and b.strip() == b'{"error":"bad request"}'):
            hits += 1
            print("DIFF", repr(v), "=>", st, b[:300], flush=True)
        time.sleep(1.1)
    print("done hits", hits, "of", len(VALUES), flush=True)

if __name__ == '__main__':
    main()
