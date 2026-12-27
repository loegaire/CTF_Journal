import sys, os, json, io, re
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/3')
from api import post, S, BASE
from drive import summarize
from step import ev_batch

def ev(sid, snaps, label=""):
    c, r = ev_batch(sid, snaps)
    s = summarize(r) if isinstance(r, dict) else r
    if isinstance(s, dict):
        print(f"-- {label}: {c} status={s.get('status')} unlocked={s.get('unlockedCount')} err={s.get('lossReason')}")
        if s.get('status') == 'lost':
            raise SystemExit("LOST: " + str(s.get('lossReason')))
    else:
        print(f"-- {label}: {c} {s}")
        raise SystemExit("bad response")
    return s

def main():
    c, d = post("/sanity/api/session", {})
    sid = d["sessionId"]; cur = d.get("text", "")
    print("SESSION", sid, repr(cur), d.get("phase"))
    if cur != "":
        print("NOT EMPTY; abort"); return
    target = "sanity-test-123AB₾"
    snaps = [target[:i+1] for i in range(len(target))]
    for i in range(0, len(snaps), 8):
        ev(sid, snaps[i:i+8], f"type{i}")
    ev(sid, ["sanity-test-99999994AB₾"], "digits67")
    ev(sid, ["sanity-test-99999994AB₾"+"June"[:i+1] for i in range(4)], "june")
    ev(sid, ["sanity-test-99999994AB₾JuneX"], "romanX")
    ev(sid, ["sanity-test-99999994AB₾JuneX"+"Preacher"[:i+1] for i in range(8)], "preacher")
    ev(sid, ["sanity-test-99999994AB₾JuneXPreacher"+"VeVII"[:i+1] for i in range(5)], "vevii")
    s = ev(sid, ["sanity-test-99999994AB₾JunePreacherVeVII"], "delX")
    # find rule 10 captcha url
    url = None
    for ru in s.get('rules', []):
        if ru.get('id') == 10:
            url = (ru.get('extra') or {}).get('captchaUrl')
    if not url:
        # try no-op delta=False to get all rules
        from api import post as p
        cc, rr = p("/sanity/api/evaluate", {"sessionId": sid, "edits": [[{"char": ch} for ch in "sanity-test-99999994AB₾JunePreacherVeVII"]], "delta": False})
        ss = summarize(rr)
        for ru in ss.get('rules', []):
            if ru.get('id') == 10:
                url = (ru.get('extra') or {}).get('captchaUrl')
    print("SID", sid)
    print("CAPTCHA_URL", url)
    if url:
        full = BASE + (url if url.startswith('/sanity') else '/sanity' + url)
        rr = S.get(full, timeout=30)
        fn = '/home/thinh/ctf/bypassctf/scratch/3/imgs/current_captcha.png'
        open(fn, 'wb').write(rr.content)
        print("saved", fn, rr.status_code, len(rr.content))
        # decode columns/runs for helper
        from PIL import Image
        import numpy as np
        a = np.array(Image.open(io.BytesIO(rr.content)).convert('L'))
        b = (a < 128)
        Image.fromarray((255 - b.astype(np.uint8)*255)).resize((a.shape[1]*6, a.shape[0]*6), Image.LANCZOS).save('/home/thinh/ctf/bypassctf/scratch/3/imgs/current_captcha_x6.png')
        print("size", a.shape)

if __name__ == "__main__":
    main()
