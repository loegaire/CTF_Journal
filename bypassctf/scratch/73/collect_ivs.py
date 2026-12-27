#!/usr/bin/env python3
"""Collect gateway response IVs (12 bytes each) via ping ops, gentle pacing.

Each response IV is 12 bytes = potentially 3 consecutive 32-bit outputs of a
Python MT19937 (random.randbytes(12)). 430 pings -> 1290 words -> every possible
624-word alignment can be tested for MT19937 state cloning.
"""
import sys, json, time, os
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

OUT = '/home/thinh/ctf/bypassctf/scratch/73/ivs.json'
N = 430
SLEEP = 0.5

def main():
    g = gw.Gateway()
    g.boot()
    recs = []
    with open(OUT, 'w') as f:
        json.dump({"sid": g.sid, "ivs": []}, f)
    for i in range(N):
        env, pt, iv = g.encrypt_env('ping', {})
        try:
            st, hd, body = g.gateway_raw(env)
        except Exception as e:
            print(f"EXC at {i}: {e}", flush=True)
            break
        if st != 200:
            print(f"FAIL at {i}: {st} {body[:120]!r}", flush=True)
            break
        try:
            j = json.loads(body)
        except Exception as e:
            print(f"BADJSON at {i}: {body[:120]!r}", flush=True)
            break
        recs.append({"seq": env["seq"], "iv": j.get("iv"), "t": time.time()})
        if (i + 1) % 10 == 0:
            with open(OUT, 'w') as f:
                json.dump({"sid": g.sid, "ivs": recs}, f)
            print(f"progress {i+1}/{N}", flush=True)
        time.sleep(SLEEP)
    with open(OUT, 'w') as f:
        json.dump({"sid": g.sid, "ivs": recs}, f)
    print(f"DONE collected {len(recs)}", flush=True)

if __name__ == '__main__':
    main()
