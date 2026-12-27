#!/usr/bin/env python3
"""Probe search args beyond q for dataset/archive/source switches."""
import sys, json, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

CASES = [
    {"dataset": "archive"}, {"dataset": "all"}, {"dataset": "operator"},
    {"collection": "archive"}, {"source": "archive"}, {"source": "all"},
    {"view": "archive"}, {"kind": "archive"}, {"type": "archive"}, {"type": "all"},
    {"index": "archive"}, {"namespace": "archive"}, {"namespace": "operator"},
    {"domain": "archive"}, {"db": "archive"}, {"database": "archive"},
    {"stream": "archive"}, {"topic": "archive"}, {"target": "archive"},
    {"archive": True}, {"include_archive": True}, {"historical": True}, {"history": True},
    {"all": True}, {"full": True}, {"admin": True}, {"operator": True}, {"raw": True},
    {"scope": "all"}, {"scope": "archive"}, {"scope": "operator"}, {"scope": "oa"},
    {"channel": "oa"}, {"channel": "archive"}, {"channel": "ops"},
    {"since": 0}, {"from": 0}, {"limit": 1000}, {"offset": 0},
    {"filter": "1=1"}, {"fields": "*"}, {"select": "*"}, {"query": "%"},
    {"prefix": ""}, {"match": "%"}, {"pattern": "%"}, {"search": "%"},
]

def main():
    g = gw.Gateway(); g.boot()
    base = g.call("search", {"q": "%"})
    print("baseline count", base.get("count"), flush=True)
    time.sleep(0.4)
    for c in CASES:
        args = {"q": "%"}; args.update(c)
        try:
            r = g.call("search", args)
        except Exception as e:
            print("EXC", c, e, flush=True); time.sleep(3); continue
        cnt = r.get("count") if isinstance(r, dict) else None
        rows = r.get("rows") if isinstance(r, dict) else None
        if cnt != 8 or (isinstance(rows, list) and len(rows) != 8):
            print("DIFF", json.dumps(c), "=> count", cnt, "len", len(rows) if isinstance(rows, list) else None,
                  json.dumps(r)[:400], flush=True)
        time.sleep(0.4)
    print("done", flush=True)

if __name__ == '__main__':
    main()
