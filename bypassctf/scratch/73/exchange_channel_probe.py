#!/usr/bin/env python3
"""Probe /api/token/exchange with channel-only / small bodies."""
import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

CASES = [
    {"channel": "oa"}, {"channel": "operator"}, {"channel": "ops"}, {"channel": "ga"},
    {"requested_channel": "oa"}, {"to_channel": "oa"}, {"target_channel": "oa"},
    {"from_channel": "ga", "to_channel": "oa"}, {"from_channel": "ga", "to_channel": "oa", "channel": "oa"},
    {"channel": "oa", "role": "operator"}, {"channel": "oa", "scope": "operator"},
    {"channel": "oa", "access": "oa"}, {"channel": "oa", "level": "oa"},
    {"channel": "oa", "reason": "incident review"}, {"reason": "incident review"},
    {"reason": "incident", "scope": "operator"}, {"purpose": "incident review", "scope": "operator"},
    {"justification": "incident review"}, {"audit": "incident review"},
]

def main():
    for c in CASES:
        st, hd, b = gw.http_post_json("/api/token/exchange", c)
        if not (st == 400 and b.strip() == b'{"error":"bad request"}'):
            print("DIFF", json.dumps(c), "=>", st, b[:300], flush=True)
        else:
            print("same", json.dumps(c)[:70], flush=True)
        time.sleep(0.8)
    print("DONE", flush=True)

if __name__ == '__main__':
    main()
