#!/usr/bin/env python3
"""Probe allowed status op with legacy-mode / flag / operator args (no bypass needed)."""
import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

CASES = [
    {"legacy": True}, {"legacy": 1}, {"legacy": "true"}, {"legacy": "yes"}, {"legacy": "1"},
    {"include_legacy": True}, {"mode": "legacy"}, {"version": "legacy"}, {"compat": True},
    {"v1": True}, {"old": True}, {"legacy_flag": True}, {"legacy_flag": 1},
    {"legacy": True, "channel": "oa"}, {"legacy": True, "role": "operator"},
    {"legacy": True, "verbose": True}, {"legacy": True, "full": True},
    {"field": "legacy_flag"}, {"fields": ["legacy_flag"]}, {"include": "legacy_flag"},
    {"show": "legacy_flag"}, {"detail": "legacy"}, {"legacy": True, "debug": True},
]

def main():
    g = gw.Gateway(); g.boot()
    base = g.call("status", {})
    print("baseline:", json.dumps(base)[:200], flush=True)
    time.sleep(0.6)
    for c in CASES:
        r = g.call("status", c)
        s = json.dumps(r)
        if '"channel": "ga"' not in s or '"legacy_flag": "bypass{status_legacy_not_the_flag}"' not in s:
            print("DIFF", json.dumps(c), "=>", s[:400], flush=True)
        time.sleep(0.7)
    print("done", flush=True)

if __name__ == '__main__':
    main()
