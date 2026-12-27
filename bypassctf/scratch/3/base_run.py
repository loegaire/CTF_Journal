"""Build a run from a fresh/empty session up to unlocking rule 10 (captcha).
Returns (sid, state_dict, last_response)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from api import post, S, BASE
from drive import chars, summarize
from step import ev_batch

def ev(sid, snaps, verbose=False):
    c, r = ev_batch(sid, snaps)
    s = summarize(r) if isinstance(r, dict) else r
    if verbose:
        if isinstance(s, dict):
            print("  EVAL", c, {k: v for k, v in s.items() if k != 'rules'},
                  [(ru.get('id'), ru.get('passed'), (ru.get('extra') or {}).get('captchaUrl')) for ru in s.get('rules', [])])
        else:
            print("  EVAL", c, s)
    return c, s

def build(sid, T=None, verbose=False, stop_at=10):
    """Assumes session content is empty or T; builds to rule 10 unlocked."""
    c, d = post("/sanity/api/session", {})
    if d.get("sessionId") != sid:
        # session changed; use the new one
        sid = d.get("sessionId")
    cur = d.get("text", "")
    if verbose: print("session", sid, repr(cur), "phase", d.get("phase"))
    if cur == "":
        target = "sanity-test-123AB₾"
        snaps = [target[:i+1] for i in range(len(target))]
        for start in range(0, len(snaps), 8):
            ev(sid, snaps[start:start+8], verbose)
        cur = target
    if cur == "sanity-test-123AB₾":
        ev(sid, ["sanity-test-99999994AB₾"], verbose); cur = "sanity-test-99999994AB₾"
    if cur == "sanity-test-99999994AB₾":
        snaps = [cur + "June"[:i+1] for i in range(4)]
        ev(sid, snaps, verbose); cur = cur + "June"
    if cur == "sanity-test-99999994AB₾June":
        ev(sid, [cur + "X"], verbose); cur = cur + "X"
    if cur == "sanity-test-99999994AB₾JuneX":
        name = "Preacher"
        ev(sid, [cur + name[:i+1] for i in range(len(name))], verbose); cur = cur + name
    if cur == "sanity-test-99999994AB₾JuneXPreacher":
        add = "VeVII"
        ev(sid, [cur + add[:i+1] for i in range(len(add))], verbose); cur = cur + add
    if cur == "sanity-test-99999994AB₾JuneXPreacherVeVII":
        cur2 = "sanity-test-99999994AB₾JunePreacherVeVII"
        ev(sid, [cur2], verbose); cur = cur2
    return sid, cur

if __name__ == "__main__":
    c, d = post("/sanity/api/session", {})
    print("session:", c, {k: v for k, v in d.items()})
    sid, T = build(d["sessionId"], verbose=True)
    print("DONE sid=", sid)
    print("TEXT=", T)
