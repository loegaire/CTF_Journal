import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/3')
from api import post
from drive import summarize
from step import ev_batch

BASE="abcdefghij"

def fresh_session():
    c,d=post("/sanity/api/session", {})
    sid=d.get("sessionId"); txt=d.get("text","")
    if txt!="":
        # kill current session with a bulk jump to get a fresh empty one
        ev_batch(sid, ["QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ"])
        c,d=post("/sanity/api/session", {})
        sid=d.get("sessionId"); txt=d.get("text","")
    return sid, txt

def type_base(sid):
    ev_batch(sid, [BASE[:i+1] for i in range(8)])
    ev_batch(sid, [BASE[:i+1] for i in range(8,10)])
    return BASE

def run_test(label, newtext):
    sid,txt=fresh_session()
    if txt=="":
        type_base(sid)
    c,r=ev_batch(sid,[newtext])
    s=summarize(r) if isinstance(r,dict) else r
    status=s.get("status") if isinstance(s,dict) else s
    reason=s.get("lossReason","") if isinstance(s,dict) else ""
    print(f"{label:32s} {BASE!r} -> {newtext!r}: {status} {reason[:40]}")
    return status

if __name__=="__main__":
    run_test("append1", "abcdefghijk")
    run_test("sub0+append1", "Abcdefghijk")
    run_test("sub0+sub9", "AbcdefghiJ")
    run_test("insert8-mid", "abcXXXXXXXXij")
    run_test("insert9-mid", "abcXXXXXXXXXij")
    run_test("insert8-end", "abcdefghijXXXXXXXX")
    run_test("insert9-end", "abcdefghijXXXXXXXXX")
    run_test("sub0+insert8mid", "AbcdeXXXXXXXXfghij")
    run_test("del1+sub0", "Abcdefghi")
    run_test("replace-last3-by8", "abcdefgXXXXXXXX")
