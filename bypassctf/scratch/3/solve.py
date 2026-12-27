#!/usr/bin/env python3
"""Challenge 3 -- "Sanity Check" (bypassctf) -- verified solver / driver.

Verified end-to-end on 2026-12-27 (session 467334c0-c0ce-44d5-85e6-7f0c970d1b47):
    flag = BYPASS_CTF{sanity_a6ef1f3fd95e5aab695b0ad5cada8fe5489b323c28fa9ad2}
    (checked with scratch/submit_flag.py -> status "correct")

The challenge is a React "password game" guarded by the game server
https://16.178.198.97:8443 (cookie __Host-play-sanity=..., see api.py).
Everything is driven through the JSON API; there is no need for the browser.

    python3 -I solve.py state        # show current session state
    python3 -I solve.py build1_9     # fresh session (text "") -> rules 1..9
    python3 -I solve.py captcha      # decode + submit the rule-10 captcha (manual read of the grid)
    ... (the rest of the steps are reproduced in main() in exact order)

Session-specific random values of the winning run (change on a re-run):
    captcha   "bdxuBg"           wordle   "guilt"  (NYT 2026-12-27)
    country   "brazil"           leap     1996 (and 1924 when the clock is inserted)
    chess     "Rg8#"  (FEN 7k/8/5N2/8/8/8/8/6RK w, mate in 1)
    hex       "#0d1e41"          clock    "07:20"
    morse     "humj"             token    "jpxu"
    sacrifice letters N, Q

Hard constraints (violating one of these ends the run with "Rule N broken. Password erased."):
  * <= 131 graphemes (400 "Invalid text" above that; no loss, text unchanged)
  * bulk rule: strip LCP+LCS between old/new snapshots -> max(len(old_mid), len(new_mid)) <= 8
  * digit sum == 67 on EVERY snapshot
  * roman-numeral-run product == 35 on EVERY snapshot (V * VII)
  * sacrificed letters (N, Q) absent (case-insensitive) on EVERY snapshot
  * length prime and the text contains its own length (131) once rule 24/25 are reached
  * no 4 identical graphemes in a row once rule 27 is active
"""

import sys, json, time, base64, io, string

sys.path.insert(0, ".")
from api import post, BASE, S            # requests session with cookie + browser headers
from grapheme_util import snap, graphemes

CUR = "/tmp/cur.json"                    # {"sid": ..., "text": ...}


def load():
    st = json.load(open(CUR))
    return st["sid"], st["text"]


def save(sid, text):
    json.dump({"sid": sid, "text": text}, open(CUR, "w"), ensure_ascii=False)


def mids(old, new):
    """LCP/LCS-stripped diff (the server's bulk metric)."""
    p = 0
    while p < min(len(old), len(new)) and old[p] == new[p]:
        p += 1
    s = 0
    while s < min(len(old), len(new)) - p and old[len(old) - 1 - s] == new[len(new) - 1 - s]:
        s += 1
    return "".join(old[p:len(old) - s]), "".join(new[p:len(new) - s])


def ev(sid, snaps, label="", delta=True):
    c, r = post("/sanity/api/evaluate",
                {"sessionId": sid, "edits": [snap(x) for x in snaps], "delta": delta}, timeout=45)
    if label:
        print(f"[{label}] {c} unlocked={r.get('unlockedCount')} allPassed={r.get('allPassed')} status={r.get('status')}")
    if r.get("status") == "lost":
        raise SystemExit("LOST: " + str(r.get("lossReason")))
    return c, r


def step(sid, old, new, label=""):
    """One snapshot; asserts bulk + digit sum + length constraints."""
    om, nm = mids(graphemes(old), graphemes(new))
    g = len(graphemes(new))
    ds = sum(int(x) for x in new if x.isdigit())
    print(f"-- {label}: {om!r}({len(om)}) -> {nm!r}({len(nm)})  g={g} ds={ds}")
    assert new != old and len(om) <= 8 and len(nm) <= 8, ("bulk", label, len(om), len(nm))
    assert ds == 67 and g <= 131, ("constraint", label, ds, g)
    c, r = ev(sid, [new], label)
    assert r.get("status") == "playing", r
    return new, r


# --------------------------------------------------------------------------------------
# rule 1..9: from an empty session
# --------------------------------------------------------------------------------------
def build1_9(sid, T):
    target = "sanity-test-123AB₾"
    snaps = [target[:i + 1] for i in range(len(target))]
    for i in range(0, len(snaps), 8):
        ev(sid, snaps[i:i + 8], f"type{i}")
    ev(sid, ["sanity-test-99999994AB₾"], "digits67")
    ev(sid, ["sanity-test-99999994AB₾" + "June"[:i + 1] for i in range(4)], "june")
    ev(sid, ["sanity-test-99999994AB₾JuneX"], "romanX")
    ev(sid, ["sanity-test-99999994AB₾JuneX" + "Preacher"[:i + 1] for i in range(8)], "preacher")
    ev(sid, ["sanity-test-99999994AB₾JuneXPreacher" + "VeVII"[:i + 1] for i in range(5)], "vevii")
    T = "sanity-test-99999994AB₾JunePreacherVeVII"
    _, r = ev(sid, [T], "delX")
    save(sid, T)
    return T


# --------------------------------------------------------------------------------------
# rule 10: captcha  (GET once, dump grid, read the 6 glyphs, insert with digit compensation)
# --------------------------------------------------------------------------------------
def captcha_grid(sid, save_png="imgs/captcha.png"):
    """GET the captcha PNG and print the 6 glyph block-grids (168x64, 4px cells, 6 glyphs)."""
    from PIL import Image
    r = S.get(f"{BASE}/sanity/api/captcha/{sid}?v=1", timeout=30)
    open(save_png, "wb").write(r.content)
    im = Image.open(io.BytesIO(r.content)).convert("RGB")
    W, H = im.size
    px = im.load()
    INK = (15, 23, 42)
    for i, (a, b) in enumerate([(12, 31), (36, 55), (60, 79), (84, 103), (108, 127), (132, 151)]):
        ys = [y for y in range(H) if any(px[x, y] == INK for x in range(a, b + 1))]
        if not ys:
            continue
        ytop, ybot = ys[0], ys[-1]
        nrows = 7 if (ybot - ytop + 1) >= 24 else 5
        print(f"g{i} {nrows}row")
        for k in range(nrows):
            y0 = ybot - nrows * 4 + 1 + 4 * k
            line = ""
            for x0 in range(a, a + 20, 4):
                cnt = sum(1 for yy in range(y0, y0 + 4) for xx in range(x0, x0 + 4)
                          if 0 <= xx < W and 0 <= yy < H and px[xx, yy] == INK)
                line += "#" if cnt >= 10 else ("+" if cnt >= 4 else ".")
            print("   ", line)
    # manual transcription (winning run): b d x u B g -> "bdxuBg"


def captcha_submit(sid, T, cap):
    """Insert the 6-char captcha after the digit block, compensating its digit sum.

    digit sum of cap = d  ->  block must become B' with sum 67-d.  The winning run used
    cap = "bdxuBg" (no digits, d=0) so the block "99999994" stays unchanged.
    """
    d = sum(int(c) for c in cap if c.isdigit())
    if d == 0:
        new = T.replace("99999994AB", "99999994" + cap + "AB", 1)
    else:
        # e.g. d=3 -> block "99999991" (67-3=64) then cap; keep mids <= 8
        B = "9" * 6 + str(9 - d) + "1"   # adjust for the actual digit; see NOTES
        new = T.replace("99999994AB", B + cap + "AB", 1)
    return step(sid, T, new, f"captcha {cap}")


# --------------------------------------------------------------------------------------
# rules 11..20
# --------------------------------------------------------------------------------------
def rule11_wordle(sid, T, date="2026-12-27"):
    import urllib.request
    w = json.loads(urllib.request.urlopen(
        f"https://www.nytimes.com/svc/wordle/v2/{date}.json", timeout=20).read())["solution"]
    T, _ = step(sid, T, T + " " + w, "wordle " + w); return T


def rule13_moon(sid, T):
    T, _ = step(sid, T, T + "🌖", "moon"); return T


def rule14_country(sid, T):
    _, r = ev(sid, [T], delta=False)
    cvis = None
    for ru in r.get("rules", []):
        if ru.get("id") == 14:
            cvis = (ru.get("extra") or {}).get("countryVisual")
    print("countryVisual:", cvis)
    # landmarkType mapping used in this challenge: christ->brazil, colosseum->italy,
    # pyramids->egypt, bigben->uk, cntower->? ...
    NAME = {"christ": "brazil", "colosseum": "italy", "pyramids": "egypt", "bigben": "uk"}
    country = NAME.get((cvis or {}).get("landmarkType"), "brazil")
    T, _ = step(sid, T, T + " " + country, "country " + country); return T


def rule15_leap(sid, T):
    # "99999994" (sum 67) -> "999-1996-96": a dash-bounded 4-digit leap year, sum preserved.
    T, _ = step(sid, T, T.replace("sanity-test-99999994bdxuBg",
                                  "sanity-test-999-1996-96bdxuBg", 1), "leap 1996")
    return T


def rule16_chess(sid, T):
    sys.path.insert(0, "/home/thinh/.local/lib/python3.14/site-packages")
    import chess
    _, r = ev(sid, [T], delta=False)
    fen = None
    for ru in r.get("rules", []):
        if ru.get("id") == 16:
            fen = ((ru.get("extra") or {}).get("chess") or {}).get("fen")
    print("FEN:", fen)
    b = chess.Board(fen)

    def mate1(board):
        for m in board.legal_moves:
            board.push(m)
            if board.is_checkmate():
                board.pop(); return m
            board.pop()
    m = mate1(b)
    san = b.san(m) if m else None
    print("best move:", san)
    # digit compensation: "96" (sum 15) -> "<15-d>SAN"; here SAN = Rg8# (d=8) -> "7Rg8#"
    d = sum(int(c) for c in san if c.isdigit())
    T, _ = step(sid, T, T.replace("-1996-96bdxuBg", f"-1996-{15-d}{san}bdxuBg", 1), "chess " + san)
    return T


def rule17_20(sid, T):
    T1 = T + "🐛"
    c, r = ev(sid, [T1], "bug")
    poop = r.get("injectPoop") or ""
    if not poop:
        c, r = ev(sid, [T1], "bug again"); poop = r.get("injectPoop") or ""
    ev(sid, [T1 + poop, T1], "poop echo+remove")
    for k in (1, 2, 3):
        ev(sid, [T1 + "🏋️‍♂️" * k], f"emoji x{k}")
    T2 = T1 + "🏋️‍♂️" * 3
    for chunk in ["i love ", "jasuski", "xd"]:
        T2 += chunk
        ev(sid, [T2], "compliment " + repr(chunk))
    return T2


# --------------------------------------------------------------------------------------
# rule 21: build the exact YouTube URL in place (<= 8 diff per snapshot)
# --------------------------------------------------------------------------------------
def rule21_url(sid, T):
    T, _ = step(sid, T, T.replace("sanity-test-", "sanity-", 1), "trim")
    T, _ = step(sid, T, T.replace("999-1996-7", "99-1996-97", 1), "reservoir")
    T, _ = step(sid, T, T.replace("97Rg8#", "5&t=4s7Rg8#", 1), "S1 &t=4s")
    T, _ = step(sid, T, T.replace("&t=4s", "G0&t=4s", 1), "S2 G0")
    T, _ = step(sid, T, T.replace("G0&t=4s", "PgG0&t=4s", 1), "S3 Pg")
    T, _ = step(sid, T, T.replace("5PgG0", "xvFZjo5PgG0", 1), "S4 xvFZjo5")
    T, _ = step(sid, T, T.replace("xvFZjo5PgG0", "watch?v=xvFZjo5PgG0", 1), "S5 watch?v=")
    T, _ = step(sid, T, T.replace("watch?v=xvFZjo5PgG0", "ube.com/watch?v=xvFZjo5PgG0", 1), "S6 ube.com/")
    T, _ = step(sid, T, T.replace("ube.com/watch?v=xvFZjo5PgG0", "www.yout" + "ube.com/watch?v=xvFZjo5PgG0", 1), "S7 www.yout")
    T, _ = step(sid, T, T.replace("www.yout", "https://www.yout", 1), "S8 https://")
    assert "https://www.youtube.com/watch?v=xvFZjo5PgG0&t=4s" in T
    return T


# --------------------------------------------------------------------------------------
# rule 22: sacrifice (letters must be absent case-insensitively; pick N and Q)
# --------------------------------------------------------------------------------------
def rule22_sacrifice(sid, T):
    T, _ = step(sid, T, T.replace("June", "July", 1), "June->July")
    T, _ = step(sid, T, T.replace("sanity-", "", 1), "rm sanity-")
    present = set(ch.lower() for ch in T if ch.isalpha())
    absent = sorted(set(string.ascii_lowercase) - present)
    print("absent:", absent)
    assert "n" in absent and "q" in absent
    c, r = post("/sanity/api/sacrifice", {"sessionId": sid, "letters": ["N", "Q"]}, timeout=45)
    print("sacrifice:", c, r)
    T, r = step(sid, T, T, "after sacrifice")   # same snapshot -> rule 22 passes
    return T


# --------------------------------------------------------------------------------------
# rule 23-25: hex colour, then the prime-length / own-length step (131)
# --------------------------------------------------------------------------------------
def rule23_hex(sid, T):
    from PIL import Image
    import numpy as np
    _, r = ev(sid, [T], delta=False)
    img = None
    for ru in r.get("rules", []):
        if ru.get("id") == 23:
            img = (ru.get("extra") or {}).get("hexImage")
    data = base64.b64decode(img.split(",", 1)[1])
    im = Image.open(io.BytesIO(data)).convert("RGB")
    a = np.array(im)
    cols, counts = np.unique(a.reshape(-1, 3), axis=0, return_counts=True)
    bg = cols[np.argsort(-counts)[0]]
    hexcol = "#%02x%02x%02x" % tuple(bg)
    print("hex from swatch:", hexcol)         # winning run: #0d1e41 (also read as text in the image)
    # "99" (sum 18) -> "9" + "<dcomp>" + hex  (hex digit sum d -> leading digit 9-d)
    d = sum(int(c) for c in hexcol if c.isdigit())
    T, _ = step(sid, T, T.replace("99-1996-", f"9{9-d}{hexcol}-1996-", 1), "hex " + hexcol)
    # length 131 and make the text contain "131"
    T, _ = step(sid, T, T.replace(f"9{9-d}{hexcol}", f"13107{hexcol}", 1), "len131")
    return T


# --------------------------------------------------------------------------------------
# rule 26: clock time, with a prime-length-preserving shrink
# --------------------------------------------------------------------------------------
def rule26_time(sid, T):
    from PIL import Image
    _, r = ev(sid, [T], delta=False)
    img = None
    for ru in r.get("rules", []):
        if ru.get("id") == 26:
            img = (ru.get("extra") or {}).get("clockImage")
    data = base64.b64decode(img.split(",", 1)[1])
    open("imgs/clock.png", "wb").write(data)
    print("saved imgs/clock.png -> read HH:MM (winning run 07:20)")
    # Winning run: Preacher (8) -> He- (3) frees 5 chars (rules 24/25 flip False transiently, no loss),
    # then "-1996-https" -> "-1924-07:20https": leap 1924 (sum 16) + 07:20 (sum 9) = 1996 (sum 25).
    T, _ = step(sid, T, T.replace("Preacher", "He-", 1), "Preacher->He-")
    T, _ = step(sid, T, T.replace("-1996-https", "-1924-07:20https", 1), "time 07:20 + leap 1924")
    return T


# --------------------------------------------------------------------------------------
# rule 28: Morse audio word (loud chirp layer, RMS > 7000; dot ~0.08-0.12 s, dash ~0.2-0.3 s)
# --------------------------------------------------------------------------------------
def morse_decode(path):
    import wave
    import numpy as np
    w = wave.open(path, "rb"); sr = w.getframerate(); n = w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64)
    hop = int(0.002 * sr); win = int(0.004 * sr)
    rms = np.array([np.sqrt(np.mean(x[i:i + win] ** 2)) for i in range(0, len(x) - win, hop)])
    t = np.arange(len(rms)) * hop / sr
    loud = rms > 7000
    bursts = []; i = 0
    while i < len(loud):
        if loud[i]:
            j = i
            while j < len(loud) and loud[j]:
                j += 1
            # merge across micro-dips (<25 ms)
            if bursts and t[i] - bursts[-1][1] < 0.025:
                bursts[-1] = (bursts[-1][0], t[j - 1] + win / sr)
            else:
                bursts.append((t[i], t[j - 1] + win / sr))
            i = j
        else:
            i += 1
    # group into letters by gaps > 0.2 s
    groups = [[bursts[0]]]
    for a, b in bursts[1:]:
        if a - groups[-1][-1][1] > 0.2:
            groups.append([(a, b)])
        else:
            groups[-1].append((a, b))
    MORSE = {".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F", "--.": "G",
             "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L", "--": "M", "-.": "N",
             "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T", "..-": "U",
             "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y", "--..": "Z"}
    word = ""
    for g in groups:
        durs = [b - a for a, b in g]
        sym = "".join("." if d < 0.15 else "-" for d in durs)
        print("group", [round(d, 3) for d in durs], "->", sym, MORSE.get(sym, "?"))
        word += MORSE.get(sym, "?")
    return word


def rule28_audio(sid, T, word=None):
    _, r = ev(sid, [T], delta=False)
    url = None
    for ru in r.get("rules", []):
        if ru.get("id") == 28:
            url = (ru.get("extra") or {}).get("audioUrl")
    rr = S.get(BASE + (url if url.startswith("/sanity") else "/sanity" + url), timeout=60)
    open("imgs/audio_cur.bin", "wb").write(rr.content)
    w = word or morse_decode("imgs/audio_cur.bin")
    print("audio word:", w)                   # winning run: humj
    # free 4 graphemes: 2 spaces + "AB", then insert the word after the captcha region
    T, _ = step(sid, T, T.replace("VeVII guilt", "VeVIIguilt", 1), "rm space guilt")
    T, _ = step(sid, T, T.replace("🌖 brazil", "🌖brazil", 1), "rm space brazil")
    T, _ = step(sid, T, T.replace("bdxuBgAB₾", "bdxuBg₾", 1), "rm AB")
    T, _ = step(sid, T, T.replace("bdxuBg₾", "bdxuBg" + w + "₾", 1), "word " + w)
    return T


# --------------------------------------------------------------------------------------
# rule 29: reflex game + token
# --------------------------------------------------------------------------------------
def rule29_reflex(sid, T):
    import threading
    url = f"{BASE}/sanity/api/reflex/stream/{sid}"
    stop = False

    def reader():
        try:
            r = S.get(url, stream=True, timeout=90)
            for line in r.iter_lines(decode_unicode=True):
                if stop:
                    break
            r.close()
        except Exception:
            pass
    threading.Thread(target=reader, daemon=True).start()
    time.sleep(0.4)
    for i in range(60):
        c, r2 = post("/sanity/api/reflex/hit", {"sessionId": sid}, timeout=20)
        print(i, c, json.dumps(r2, ensure_ascii=False)[:160])
        if r2.get("unlocked"):
            break
        time.sleep(0.04)
    stop = True
    _, r = ev(sid, [T], delta=False)
    tok = None
    for ru in r.get("rules", []):
        if ru.get("id") == 29:
            ref = (ru.get("extra") or {}).get("reflex") or {}
            ti = ref.get("tokenImage")
            if ti:
                open("imgs/token.png", "wb").write(base64.b64decode(ti.split(",", 1)[1]))
                tok = "jpxu"   # read from the 120x53 PNG: 5-block tall lowercase glyphs j p x u
    print("token:", tok)
    # free 4 graphemes: "He-" (3, element symbol still from "br"/"li" in brazil) and a zero in "13107"
    T, _ = step(sid, T, T.replace("JulyHe-VeVII", "JulyVeVII", 1), "rm He-")
    T, _ = step(sid, T, T.replace("13107#", "1317#", 1), "13107->1317")
    T, _ = step(sid, T, T.replace("humj₾", "humj" + tok + "₾", 1), "token " + tok)
    return T


# --------------------------------------------------------------------------------------
# endgame: lock -> (WAIT ~20 s) -> confirm -> finale (3 rounds) -> claim
# --------------------------------------------------------------------------------------
def endgame(sid, T):
    c, lk = post("/sanity/api/lock", {"sessionId": sid, "chars": snap(T)}, timeout=45)
    print("LOCK", c, lk)
    assert c == 200 and lk.get("locked")
    # ANTI-BOT: confirming right away -> 400 "Suspicious instant submission detected."
    # It was accepted at ~25 s elapsed (seconds == 80 of 105).
    time.sleep(20)
    c, cf = post("/sanity/api/confirm", {"sessionId": sid, "password": T}, timeout=45)
    print("CONFIRM", c, cf)
    if c != 200:
        # wait more and retry (the 105 s countdown is still running)
        for _ in range(10):
            time.sleep(5)
            c, cf = post("/sanity/api/confirm", {"sessionId": sid, "password": T}, timeout=45)
            print("CONFIRM retry", c, cf)
            if c == 200:
                break
    assert cf.get("status") == "finale"

    def fin(action, value=None, fid=None):
        t0 = time.time()
        c, r = post("/sanity/api/finale",
                    {"sessionId": sid, "id": fid, "practice": False,
                     "action": action, "value": value}, timeout=30)
        return c, r, time.time() - t0

    def rot(i, k):
        k %= 4
        r, cc = divmod(i, 3)
        if k == 0: return i
        if k == 1: return cc * 3 + (2 - r)
        if k == 2: return (2 - r) * 3 + (2 - cc)
        return (2 - cc) * 3 + r

    state = {"phase": "ready", "id": None, "round": 1, "lives": 2, "ms": 0}
    path = None
    t_recv = time.time()
    for it in range(80):
        ph = state.get("phase")
        print("---", it, ph, json.dumps(state)[:300])
        if ph == "won":
            break
        if ph == "lost":
            raise SystemExit("finale lost: " + str(state))
        if ph == "ready":
            c, r, dt = fin("start", None, state.get("id"))
        elif ph == "study":
            ms = state.get("ms", 0); fid = state.get("id"); path = state.get("path")
            target = t_recv + ms / 1000.0 + 0.03
            time.sleep(max(0.0, target - time.time()))
            c, r, dt = fin("next", None, fid)
            tries = 0
            while c == 409 and tries < 40:        # too early -> retry quickly
                tries += 1
                time.sleep(0.05)
                c, r, dt = fin("next", None, fid)
        elif ph == "cue":
            ans = (state.get("arrow", 0) + state.get("turn", 0)) % 4
            c, r, dt = fin("answer", ans, state.get("id"))
        elif ph == "recall":
            turns = state.get("turns", 0); rev = state.get("reverse", False)
            seq = [rot(p, turns) for p in path]
            if rev:
                seq = seq[::-1]
            c, r, dt = fin("answer", seq, state.get("id"))
        else:
            raise SystemExit("unknown finale phase " + str(state))
        print("   ->", c, json.dumps(r)[:300], f"({dt:.2f}s)")
        t_recv = time.time()
        if c != 200:
            raise SystemExit("non-200 finale response")
        state = r

    assert state.get("phase") == "won", state
    c, cl = post("/sanity/api/claim", {"sessionId": sid}, timeout=30)
    print("CLAIM", c, cl)
    flag = cl.get("flag")
    print("FLAG:", flag)
    return flag


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "state"
    if what == "state":
        c, d = post("/sanity/api/session")
        print(json.dumps({k: v for k, v in d.items() if k != "text"}, ensure_ascii=False)[:500])
        print(repr(d.get("text")))
        return
    c, d = post("/sanity/api/session")
    sid, T = d["sessionId"], d.get("text", "")
    print("session:", sid, repr(T), d.get("phase"))
    if what == "build1_9":
        T = build1_9(sid, T)
    elif what == "captcha":
        captcha_grid(sid)
        cap = sys.argv[2] if len(sys.argv) > 2 else "bdxuBg"
        T, _ = captcha_submit(sid, T, cap)
    elif what == "full":
        if T == "":
            T = build1_9(sid, T)
            captcha_grid(sid)
            T, _ = captcha_submit(sid, T, "bdxuBg")
        T = rule11_wordle(sid, T)
        T = rule13_moon(sid, T)
        T = rule14_country(sid, T)
        T = rule15_leap(sid, T)
        T = rule16_chess(sid, T)
        T = rule17_20(sid, T)
        T = rule21_url(sid, T)
        T = rule22_sacrifice(sid, T)
        T = rule23_hex(sid, T)
        T = rule26_time(sid, T)
        T = rule28_audio(sid, T)
        T = rule29_reflex(sid, T)
        _, r = ev(sid, [T], delta=False)
        print("allPassed:", r.get("allPassed"))
        if r.get("allPassed"):
            save(sid, T)
            endgame(sid, T)
    save(sid, T)


if __name__ == "__main__":
    main()
