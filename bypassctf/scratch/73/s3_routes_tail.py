#!/usr/bin/env python3
"""Probe remaining slice of validation/execution route paths via GET 405 oracle."""
import sys, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

w1 = ["validate","validation","verify","check","authorize","authorise","authz","policy","enforce","evaluate",
    "decide","allow","permission","permissions","can","run","execute","exec","dispatch","invoke","perform",
    "apply","call","handle","process","submit","request","requests","op","ops","operation","operations",
    "handler","handlers","sandbox","worker","runner","job","jobs","task","tasks","queue","gateway","gateway2",
    "operator","operators","access","grant","grants","relay","proxy","forward","tunnel","bridge","shell"]
w2 = ["validate","run","execute","exec","dispatch","invoke","apply","call","handle","process","submit","check",
    "verify","authorize","evaluate","op","request","operator","access","gateway"]
paths = set()
for a in w1:
    paths.add(f"/api/{a}")
    for b in w2:
        paths.add(f"/api/{a}/{b}")
        paths.add(f"/api/{a}/v1/{b}")
sp = sorted(paths)
start, end = int(sys.argv[1]), int(sys.argv[2])
sl = sp[start:end]
print(f"slice {start}:{end} len {len(sl)}", flush=True)
hits = 0; errs = 0
for i, p in enumerate(sl):
    try:
        st, hd, b = gw.http_get(p, timeout=6)
    except Exception as e:
        errs += 1; print("ERR", p, str(e)[:40], flush=True); time.sleep(1.5)
        if errs >= 5: print("abort", flush=True); break
        continue
    if not (st == 404 and b.strip() == b'{"error":"not found"}'):
        hits += 1; print("HIT", st, p, "Allow:", hd.get("Allow", ""), len(b), b[:110], flush=True)
    time.sleep(0.26)
    if (i + 1) % 100 == 0: print("progress", start + i + 1, "hits", hits, "errs", errs, flush=True)
print("DONE", hits, "hits", errs, "errs", flush=True)
