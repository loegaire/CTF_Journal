#!/usr/bin/env python3
"""GET route-oracle sweep of /api/<new-ns>/<suffix> for namespaces not covered before.
Any non-404 (incl. 405 = route exists, POST-only) is reported."""
import sys, time
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/73')
import gw

NS = ["admin","operators","ops","internal","debug","box","files","flag","archive","gateway","gw",
      "auth","console","panel","review","incident","data","metrics","rules","users","user","me",
      "system","staff","noc","oncall","audit","ingest","export"]
SUF = ["","index","list","read","file","files","flag","status","token","access","exchange","issue",
       "grant","run","exec","cmd","shell","debug","info","config","logs","archive","export","download",
       "query","search","verify","operator","box","me","whoami"]

def main():
    paths = [f"/api/{n}/{s}" for n in NS for s in SUF]
    print("paths", len(paths), flush=True)
    hits = 0; errs = 0
    for i, p in enumerate(paths):
        try:
            st, hd, b = gw.http_get(p, timeout=12)
        except Exception as e:
            errs += 1
            print("ERR", p, str(e)[:60], flush=True); time.sleep(2.0); continue
        if st != 404 or b.strip() != b'{"error":"not found"}':
            hits += 1
            print("HIT", st, p, "Allow:", hd.get("Allow", ""), "len", len(b), b[:140], flush=True)
        time.sleep(0.5)
        if (i + 1) % 100 == 0:
            print("progress", i + 1, "hits", hits, "errs", errs, flush=True)
    print("done", len(paths), "hits", hits, "errs", errs, flush=True)

if __name__ == '__main__':
    main()
