import concurrent.futures, urllib.request, urllib.error, sys
from cont_admin import ADMIN_TOK, B
words = []
for line in open('/home/thinh/SecLists/Discovery/Web-Content/common.txt', errors='ignore'):
    w = line.strip()
    if w and not w.startswith('#'): words.append(w)
prefixes = ["/", "/api/", "/admin/", "/backoffice/", "/internal/"]
paths = sorted({p + w for p in prefixes for w in words})
print("total", len(paths), flush=True)
def get(path):
    req = urllib.request.Request(B + path, headers={"Cookie": f"ct_session={ADMIN_TOK}"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r: return path, r.status
    except urllib.error.HTTPError as e: return path, e.code
    except Exception: return path, -1
hits = 0
with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
    for path, st in ex.map(get, paths, chunksize=16):
        if st not in (404, -1):
            hits += 1
            print("HIT", st, path, flush=True)
print("DONE hits", hits, flush=True)
