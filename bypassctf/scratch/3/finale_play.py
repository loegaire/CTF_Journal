import sys, json, time
sys.path.insert(0, '.')
from api import post

sid = json.load(open('/tmp/cur.json'))['sid']
LOG = open('finale_log2.txt','w')
def log(*a):
    print(*a); print(*a, file=LOG); LOG.flush()

def fin(action, value=None, fid=None):
    t0=time.time()
    c, r = post("/sanity/api/finale", {"sessionId": sid, "id": fid, "practice": False, "action": action, "value": value}, timeout=30)
    return c, r, time.time()-t0

def rot(i, k):
    k %= 4
    r, c = divmod(i, 3)
    if k==0: return i
    if k==1: return c*3 + (2-r)
    if k==2: return (2-r)*3 + (2-c)
    return (2-c)*3 + r

state = {"phase":"ready","id":None,"round":1,"lives":2,"ms":0}
path = None
t_recv = time.time()
for it in range(80):
    ph = state.get("phase")
    log("--- iter", it, "phase", ph, "round", state.get("round"), "lives", state.get("lives"), "ms", state.get("ms"), "|", json.dumps(state)[:400])
    if ph == "won": break
    if ph == "lost": log("LOST", state); raise SystemExit("lost")
    if ph == "ready":
        c, r, dt = fin("start", None, state.get("id"))
    elif ph == "study":
        ms = state.get("ms", 0); fid = state.get("id")
        path = state.get("path")
        target = t_recv + ms/1000.0 + 0.03
        time.sleep(max(0.0, target - time.time()))
        c, r, dt = fin("next", None, fid)
        tries=0
        while c == 409 and tries < 40:
            tries += 1
            log("   409 on next; retry", tries, json.dumps(r)[:120])
            time.sleep(0.05)
            c, r, dt = fin("next", None, fid)
    elif ph == "cue":
        ans = (state.get("arrow",0) + state.get("turn",0)) % 4
        c, r, dt = fin("answer", ans, state.get("id"))
    elif ph == "recall":
        turns = state.get("turns",0); rev = state.get("reverse", False); cnt=state.get("count")
        seq = [rot(p, turns) for p in path]
        if rev: seq = seq[::-1]
        log("recall: path", path, "turns", turns, "rev", rev, "cnt", cnt, "-> seq", seq)
        c, r, dt = fin("answer", seq, state.get("id"))
    else:
        log("unknown phase", state); raise SystemExit("unknown")
    log("   ->", c, json.dumps(r)[:500], f"({dt:.2f}s)")
    t_recv = time.time()
    if c != 200:
        log("NON-200", c, r); raise SystemExit("non200")
    state = r

log("FINAL STATE:", json.dumps(state)[:600])
if state.get("phase") == "won":
    c, cl = post("/sanity/api/claim", {"sessionId": sid}, timeout=30)
    log("CLAIM", c, json.dumps(cl)[:500])
    json.dump({"sid":sid,"state":state,"claim":cl}, open('/tmp/claim.json','w'), ensure_ascii=False)
