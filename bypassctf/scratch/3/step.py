import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from api import post
from drive import chars, summarize, ev

def ev_batch(sid, snapshots, delta=True):
    return post("/sanity/api/evaluate", {"sessionId": sid, "edits": [chars(s) for s in snapshots], "delta": delta})

if __name__ == "__main__":
    sid = sys.argv[1]
    texts = sys.argv[2:]
    for t in texts:
        c, r = ev(sid, t)
        print("=== TEXT", repr(t), "HTTP", c)
        print(json.dumps(summarize(r), indent=1)[:2500])
