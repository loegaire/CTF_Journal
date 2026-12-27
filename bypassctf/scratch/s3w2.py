import asyncio, json, base64, os, re, sys, random, time, glob, subprocess

sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch")
from sanity_step import boot
from playwright.async_api import async_playwright

SP = "/home/thinh/ctf/bypassctf/scratch"
OCR = None

def get_ocr():
    global OCR
    if OCR is None:
        from rapidocr_onnxruntime import RapidOCR
        OCR = RapidOCR()
    return OCR

def ocr_img(path):
    res, _ = get_ocr()(path)
    return " ".join(x[1] for x in res) if res else ""

def vlm_read(path):
    try:
        r = subprocess.run(["python3", "/home/thinh/ctf/bypassctf/scratch/vlm_ask.py",
                            "qwen2.5vl:3b", "Read all text in this image verbatim, exactly.", path],
                           capture_output=True, text=True, timeout=90)
        lines = []
        for l in r.stdout.strip().splitlines():
            l = l.strip()
            if not l or l.startswith("==") or "done_reason" in l:
                continue
            lines.append(l)
        for l in lines:
            if 3 <= len(l) <= 12:
                return l
        return lines[0] if lines else ""
        return lines[-1] if lines else ""
    except Exception as e:
        log("vlm err", e)
        return ""

def log(*a):
    print(f"[{time.strftime('%H:%M:%S')}]", *a, flush=True)

_CALL_N = [0]
def s3w2_call_count():
    _CALL_N[0] += 1
    return _CALL_N[0] - 1

TURN_NAMES = ["Follow", "Turn right 90°", "Opposite", "Turn left 90°"]
ARROWS = ["↑", "→", "↓", "←"]
KEYS = ["ArrowUp", "ArrowRight", "ArrowDown", "ArrowLeft"]
ROTS = ["No rotation", "Rotate 90° clockwise", "Rotate 180°", "Rotate 90° counterclockwise"]

def rot(i, turns):
    r, c = divmod(i, 3)
    return [i, c * 3 + (2 - r), (2 - r) * 3 + (2 - c), (2 - c) * 3 + r][turns] if turns else i

async def state(page):
    return await page.evaluate("""() => ({
      text: document.body.innerText.replace(/\\n+/g, ' | '),
      value: document.querySelector('#entry')?.value,
      hasLock: !!document.querySelector('.final-lock-banner'),
      hasConfirm: !!document.querySelector('.confirm-input'),
      totalRules: document.querySelectorAll('.rule-card').length,
      failing: [...document.querySelectorAll('.rule-card')].filter(c => !c.className.includes('passed')).map(c => c.querySelector('.rule-number')?.innerText),
      hasSacrifice: !!document.querySelector('.sacrifice-box'),
      sacrificeConfirmed: !!document.querySelector('.sacrificed-banner'),
      sacrificeKeys: [...document.querySelectorAll('.sacrifice-box .sacrifice-key')].map(b => b.textContent),
      finaleSection: !!document.querySelector('.finale'),
    })""")

async def graphemes(page, s):
    return await page.evaluate("(s) => [...new Intl.Segmenter('en',{granularity:'grapheme'}).segment(s)].length", s)

async def del_ranges(page, ta, ranges):
    """ranges: list of (start,end) in the CURRENT value, deleted from last to first."""
    val = await ta.input_value()
    for i, j in sorted(ranges, reverse=True):
        await ta.evaluate(f"el => {{ el.focus(); el.setSelectionRange({i}, {j}); }}")
        await page.keyboard.press("Backspace")
        await asyncio.sleep(0.7)

async def save_first_failing_prompt(page):
    cards = await page.query_selector_all(".rule-card")
    for card in cards:
        cls = await card.get_attribute("class") or ""
        if "passed" in cls:
            continue
        img = await card.query_selector(".rule-prompt-img")
        if not img:
            return None, None, card
        src = await img.get_attribute("src")
        if not src or not src.startswith("data:"):
            return None, None, card
        hdr, b64 = src.split(",", 1)
        fn = f"{SP}/s3failing.png"
        open(fn, "wb").write(base64.b64decode(b64))
        num = await (await card.query_selector(".rule-number")).inner_text()
        return fn, num, card
    return None, None, None

def digit_removals_for_sum8(val):
    """find 1-3 single-char positions whose digit values sum to 8; return list of (idx, idx+1)."""
    digits = [(i, int(c)) for i, c in enumerate(val) if c.isdigit()]
    for i, d in digits:
        if d == 8:
            return [(i, i + 1)], 1
    for (i1, d1), (i2, d2) in itertools_multi(digits):
        if i2 > i1 and d1 + d2 == 8:
            return [(i1, i1 + 1), (i2, i2 + 1)], 2
    return None, 0

def itertools_multi(items):
    for a in range(len(items)):
        for b in range(len(items)):
            if a != b:
                yield items[a], items[b]

ANSWER_WORDS = ["react", "june", "preacher", "egypt", "vevii", "jasuskixd", "itsover69", "devjr", "4nsh_007", "jack_sparrow"]

def safe_spans(val, width, want_dsum=None):
    """all (i,j) spans of ASCII [a-z0-9-] chars of exactly `width`, not inside answer words,
    optionally with digit sum == want_dsum."""
    out = []
    n = len(val)
    for i in range(0, n - width + 1):
        span = val[i:i + width]
        ok = True
        for ch in span:
            if not (ch.isascii() and (ch.islower() or ch.isdigit() or ch == "-")):
                ok = False; break
        if not ok:
            continue
        ctx = val[max(0, i - 12):i + width + 12].lower()
        if any(w in ctx for w in ANSWER_WORDS):
            continue
        dsum = sum(int(c) for c in span if c.isdigit())
        if want_dsum is not None and dsum != want_dsum:
            continue
        out.append((i, i + width))
    return out

async def replace_span(page, ta, i, j, repl):
    import json as _json
    await ta.evaluate("""(el, s) => {
      const p = JSON.parse(s);
      el.focus();
      el.setSelectionRange(p.i, p.j);
      document.execCommand('insertText', false, p.repl);
    }""", _json.dumps({"i": i, "j": j, "repl": repl}))
    await asyncio.sleep(1.2)

async def fix_length_rule(page, ta, instr):
    val = await ta.input_value()
    C = len(val)
    g = await graphemes(page, val)
    log(f"length rule: cp={C} g={g} instr={instr!r}")
    target = C  # ASCII-only edits keep every length measure equal
    tstr = str(target)
    for w in range(max(3, len(tstr)), len(tstr) + 5):
        R = "0" * (w - len(tstr)) + tstr
        D = sum(int(c) for c in R)
        spans = safe_spans(val, w, D)
        log(f"length fix: R={R} D={D} spans={len(spans)}")
        if spans:
            i, j = spans[0]
            await replace_span(page, ta, i, j, R)
            await asyncio.sleep(7)
            nv = await ta.input_value()
            st = await state(page)
            log(f"after length fix: len={len(nv)} failing={st['failing']}")
            return not st["failing"]
    return False

MORSE = {'A':'.-','B':'-...','E':'.','F':'..-.','G':'--.','H':'....','J':'.---','M':'--','O':'---','P':'.--.','S':'...','T':'-','U':'..-','V':'...-','W':'.--','X':'-..-','Y':'-.--','Z':'--..'}
MORSE_REV = {v: k for k, v in MORSE.items()}

def decode_morse_wav(path):
    import wave, numpy as np
    w = wave.open(path, 'rb')
    sr, nch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
    raw = w.readframes(n); w.close()
    if sw == 2:
        x = np.frombuffer(raw, dtype=np.int16).astype(np.float64)
    elif sw == 4:
        x = np.frombuffer(raw, dtype=np.int32).astype(np.float64)
    else:
        x = np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128
    if nch > 1:
        x = x[::nch]
    win = max(1, sr // 200)  # 5 ms
    env = np.abs(x)
    k = np.ones(win) / win
    env = np.convolve(env, k, mode='same')
    thr = 0.25 * env.max()
    on = env > thr
    runs = []
    cur = on[0]; start = 0
    for i in range(1, len(on)):
        if on[i] != cur:
            runs.append((cur, (i - start) * 1000.0 / sr))
            cur = on[i]; start = i
    runs.append((cur, (len(on) - start) * 1000.0 / sr))
    ons = sorted(dur for state, dur in runs if state)
    if not ons:
        return ""
    unit = min(ons)
    letters = []
    sym = ""
    for state, dur in runs:
        if state:
            sym += "." if dur < unit * 2 else "-"
        else:
            if dur >= unit * 2 and sym:
                letters.append(MORSE_REV.get(sym, "?")); sym = ""
    if sym:
        letters.append(MORSE_REV.get(sym, "?"))
    return "".join(letters)

async def slow_type(page, ta, s):
    for i in range(0, len(s), 6):
        await ta.type(s[i:i+6], delay=random.uniform(190, 320))
        await asyncio.sleep(random.uniform(1.0, 2.0))

def roman_product(text):
    ROMVAL = {"I":1,"II":2,"III":3,"IV":4,"V":5,"VI":6,"VII":7,"VIII":8,"IX":9,"X":10,"XL":40,"L":50,"XC":90,"C":100,"CD":400,"D":500,"CM":900,"M":1000}
    p = 1
    for t in re.findall(r"[IVXLCDM]+", text):
        p *= ROMVAL.get(t, 1)
    return p

def roman_factorization(n):
    ROMVAL = {"I":1,"II":2,"III":3,"IV":4,"V":5,"VI":6,"VII":7,"VIII":8,"IX":9,"X":10,"XL":40,"L":50,"XC":90,"C":100,"CD":400,"D":500,"CM":900,"M":1000}
    vals = sorted(ROMVAL.values(), reverse=True)
    best = None
    def rec(rem, seq):
        nonlocal best
        if best and len(seq) >= len(best): return
        if rem == 1:
            best = seq[:]; return
        for v in vals:
            if rem % v == 0 and v <= rem:
                seq.append(v); rec(rem // v, seq); seq.pop()
    rec(n, [])
    if best is None: return None
    v2t = {v: k for k, v in ROMVAL.items()}
    return "-".join(v2t[v] for v in best)

LANDMARK_COUNTRY = {"torii":"Japan","eiffel":"France","christ":"Brazil","pyramids":"Egypt","colosseum":"Italy","opera":"Australia","fjord":"Norway","taj":"India","chichen":"Mexico","parthenon":"Greece","cntower":"Canada","bigben":"United Kingdom"}
MODS = ["jasuskixd","devjr","Preacher","itsover69","Jack_Sparrow","4NSH_007"]
MONTHS = ["January","February","March","April","May","June","July","August","September","October","November","December"]
CURRENCY = "₾₮₭֏៛؋⃀ƒ₹₩₪₫₴₦₲₵₡₱฿₺₼₽₸"

async def handle_rule(page, ta, num, instr, val):
    low = instr.lower()
    def has_any(lst): return any(x.lower() in val.lower() for x in lst)
    async def append(s):
        await ta.click(); await ta.press("End")
        await slow_type(page, ta, s)
        await asyncio.sleep(6)
        st = await state(page)
        return not st["failing"]
    m = re.search(r"at least (\d+) characters", low)
    if m:
        need = int(m.group(1))
        if len(val) < need:
            return await append("SanityCheck2026"[:need - len(val)])
        return None
    if "length of your password" in low:
        return await fix_length_rule(page, ta, instr)
    if "morse" in low and "audio" in low:
        card = await page.query_selector_all(".rule-card")
        src = None
        for c in card:
            cls = await c.get_attribute("class") or ""
            if "passed" in cls:
                continue
            a = await c.query_selector("audio.morse-audio")
            if a:
                src = await a.get_attribute("src")
                break
        if not src:
            log("no audio element found")
            return False
        data64 = await page.evaluate("""async (u) => {
          const r = await fetch(u, {credentials: 'include'});
          const b = await r.blob();
          const fr = new FileReader();
          fr.readAsDataURL(b);
          await new Promise(res => fr.onload = res);
          return fr.result;
        }""", src)
        if not data64 or "," not in data64:
            log("audio fetch failed:", str(data64)[:80])
            return False
        raw = base64.b64decode(data64.split(",", 1)[1])
        fn = f"{SP}/s3morse.wav"
        if not raw.startswith(b"RIFF"):
            open(f"{SP}/s3morse_raw", "wb").write(raw)
            import subprocess as sp2
            rr = sp2.run(["ffmpeg", "-y", "-i", f"{SP}/s3morse_raw", "-ar", "16000", "-ac", "1",
                          "-c:a", "pcm_s16le", fn], capture_output=True)
            if not open(fn, "rb").read(4) == b"RIFF":
                log("ffmpeg convert failed", rr.stderr[-200:])
                return False
        else:
            open(fn, "wb").write(raw)
        word = decode_morse_wav(fn)
        log("morse decoded:", word)
        if word and "?" not in word:
            cur = await ta.input_value()
            if word not in cur:
                await ta.click(); await ta.press("End")
                await ta.type(word, delay=160)
            await asyncio.sleep(6)
            st = await state(page)
            return not st["failing"]
        return False
    if "uppercase" in low:
        return None if any(c.isupper() for c in val) else await append("AB")
    if "special character" in low:
        return None if any(not c.isalnum() and c not in CURRENCY and c not in "💩🐛🌖" for c in val) else await append("!")
    if "month" in low:
        return None if has_any(MONTHS) else await append("June")
    if "wordle" in low:
        return None if "react" in val.lower() else await append("react")
    if "periodic table" in low:
        els = ["He","Li","Be","Ne","Na","Mg","Al","Si","Cl","Ar","Ca","Sc","Ti","Cr","Mn","Fe","Co","Ni","Cu","Zn","Kr","Xe","Fe","Au","Ag","Sn","Pb","Re","Os","Ir","Pt","Hg","Br"]
        return None if any(e.lower() in val.lower() for e in els) else await append("Xe")
    if "moon" in low:
        return None if any(m in val for m in ["🌖","🌗","🌘","🌙","🌕","🌒","🌓","🌔"]) else await append("🌖")
    if "roman numerals" in low and "multiply" in low:
        mm = re.search(r"multiply to (\d+)", low)
        tgt = int(mm.group(1)); cur = roman_product(val)
        if cur == tgt: return None
        if cur == 1:
            f = roman_factorization(tgt)
            return await append("-" + f) if f else False
        if tgt % cur == 0:
            ROMVAL = {1:"I",2:"II",3:"III",4:"IV",5:"V",6:"VI",7:"VII",8:"VIII",9:"IX",10:"X"}
            tok = ROMVAL.get(tgt // cur)
            if tok: return await append("-" + tok)
        # product doesn't divide target: replace ONE bad roman run in a single content change
        # (select + insertText) with the factorization of the remaining path to the target.
        runs = list(re.finditer(r"[IVXLCDM]+", val))
        ROMVAL = {"I":1,"II":2,"III":3,"IV":4,"V":5,"VI":6,"VII":7,"VIII":8,"IX":9,"X":10,"XL":40,"L":50,"XC":90,"C":100,"CD":400,"D":500,"CM":900,"M":1000}
        for r in sorted(runs, key=lambda x: -ROMVAL.get(x.group(), 1)):
            rest_val = ROMVAL.get(r.group(), 1)
            new_p = cur // rest_val
            if tgt % new_p == 0:
                f = roman_factorization(tgt // new_p)
                if f:
                    log(f"roman: replacing {r.group()!r} (p {cur} -> {new_p}) with -{f}")
                    await replace_span(page, ta, r.start(), r.end(), "-" + f)
                    await asyncio.sleep(7)
                    st = await state(page)
                    return not st["failing"]
        await asyncio.sleep(6)
        return None
    if "roman numeral" in low:
        return None if re.search(r"[IVXLCDM]", val) else await append("V")
    if "add up to" in low:
        mm = re.search(r"add up to (\d+)", low)
        tgt = int(mm.group(1)); cur = sum(int(c) for c in val if c.isdigit())
        if cur == tgt: return None
        if cur < tgt:
            diff = tgt - cur
            s = "9" * (diff // 9) + (str(diff % 9) if diff % 9 else "")
            return await append(s)
        return None  # over target: needs deletion, handle manually
    if "currency" in low:
        # rotate through the server's non-famous sign set; membership alone can mislead
        signs = ["₸", "₾", "₭", "֏", "៛", "؋", "₮"]
        pick = signs[s3w2_call_count() % len(signs)]
        return await append(pick)
    if "moderator" in low:
        return None if has_any(MODS) else await append("Preacher")
    if "captcha" in low:
        cardel = await page.query_selector_all(".rule-card")
        for c in cardel:
            cls = await c.get_attribute("class") or ""
            if "passed" in cls: continue
            cap = await c.query_selector(".captcha-img")
            if cap:
                src = await cap.get_attribute("src")
                from urllib.parse import urljoin
                d64 = await page.evaluate("""async (u) => { const r = await fetch(u, {credentials:'include'}); const b = await r.blob(); const fr = new FileReader(); fr.readAsDataURL(b); await new Promise(res=>fr.onload=res); return fr.result; }""", src)
                fn = f"{SP}/s3cap.png"
                if d64 and "," in d64:
                    open(fn, "wb").write(base64.b64decode(d64.split(",", 1)[1]))
                    from PIL import Image
                    im = Image.open(fn)
                    im.resize((im.width * 4, im.height * 4), Image.LANCZOS).save(fn + ".x4.png")
                    code = re.sub(r"[^A-Za-z0-9]", "", ocr_img(fn + ".x4.png"))
                    vcode = re.sub(r"[^A-Za-z0-9]", "", vlm_read(fn + ".x4.png"))
                    log("captcha: ocr=", code, "vlm=", vcode)
                    # per-glyph VLM readings (6 slots of 20px)
                    glyphs = []
                    segs = [(12, 31), (36, 55), (60, 79), (84, 103), (108, 127), (132, 151)]
                    import subprocess as _sp
                    from PIL import Image as _Im
                    _im = _Im.open(fn)
                    for gi, (ga, gb) in enumerate(segs):
                        crop = _im.crop((ga - 2, 8, gb + 3, 42))
                        crop = crop.resize((crop.width * 8, crop.height * 8), _Im.LANCZOS)
                        gf = f"{SP}/s3cap_g{gi}.png"
                        crop.save(gf)
                        gr = _sp.run(["python3", f"{SP}/vlm_ask.py", "qwen2.5vl:3b",
                                      "This image shows ONE character from a captcha. Reply with just that single character.",
                                      gf], capture_output=True, text=True, timeout=120)
                        gch = ""
                        for gl in gr.stdout.splitlines():
                            gl = gl.strip()
                            if not gl or gl.startswith("==") or "done_reason" in gl:
                                continue
                            gch = re.sub(r"[^A-Za-z0-9]", "", gl)
                            if gch:
                                break
                        glyphs.append(gch[:1])
                    log("captcha glyphs:", glyphs)
                    # build per-position candidate sets
                    import itertools as _it
                    sets = []
                    for i in range(6):
                        s = set()
                        for src in (vcode, code):
                            if len(src) == 6 and i < len(src):
                                s.add(src[i].lower()); s.add(src[i].upper())
                        if i < len(glyphs) and glyphs[i]:
                            s.add(glyphs[i].lower()); s.add(glyphs[i].upper())
                        if not s:
                            s = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
                        sets.append(sorted(s))
                    # order whole-code readings first
                    cands = []
                    for src in (code, vcode):
                        if src and len(src) == 6:
                            cands.append(src)
                    total = 1
                    for s in sets:
                        total *= len(s)
                    for combo in _it.product(*sets):
                        v = "".join(combo)
                        if v not in cands:
                            cands.append(v)
                        if len(cands) >= 300:
                            break
                    log("captcha candidates:", len(cands), "total space", total)
                    new = [c for c in cands if c not in val]
                    ruleno = await c.evaluate("el => (el.querySelector('.rule-number')?.innerText || '').trim()")
                    # bulk test: insert all candidates at once, then poll for pass
                    blob = " " + " ".join(new[:250])
                    log("captcha bulk insert", len(new[:250]), "cands", len(blob), "chars")
                    await ta.click(); await ta.press("End")
                    await ta.evaluate("""(el, s) => { el.focus(); el.setSelectionRange(el.value.length, el.value.length); document.execCommand('insertText', false, s); }""", blob)
                    for _ in range(40):
                        await asyncio.sleep(1.0)
                        passed = await page.evaluate("""(n) => { const c = [...document.querySelectorAll('.rule-card')].find(e => ((e.querySelector('.rule-number')?.innerText)||'').trim() === n); return c ? c.className.includes('passed') : null; }""", ruleno)
                        if passed:
                            log("captcha PASSED (bulk)")
                            return True
                    # none worked: refresh the captcha
                    rf = await c.query_selector("button.icon-btn")
                    if rf:
                        await rf.click(); await asyncio.sleep(2)
        return None
    if "country" in low:
        data = await page.evaluate("""() => {
          const svg = document.querySelector('.country-card svg'); if (!svg) return null;
          const out = {fills: [], texts: [], transforms: []};
          svg.querySelectorAll('*').forEach(el => { const f = el.getAttribute && el.getAttribute('fill'); if (f) out.fills.push(f);
            if (el.tagName === 'text') out.texts.push(el.textContent);
            if (el.tagName === 'g' && el.getAttribute('transform')) out.transforms.push(el.getAttribute('transform')); });
          return out; }""")
        if not data: return None
        fills = " ".join(data["fills"]); blob = json.dumps(data)
        land = None
        sig = [("cntower", "ellipse" in blob), ("bigben", "#fefae0" in fills), ("chichen", "#ddb892" in fills and "#b08968" in fills),
               ("colosseum", "#7f5539" in fills), ("taj", "#adb5bd" in fills and "Q" in blob), ("christ", "#2d6a4f" in fills),
               ("fjord", "#457b9d" in fills and "#1d3557" in fills), ("torii", "#d90429" in fills), ("eiffel", "#3d405b" in fills),
               ("pyramids", "#e7b15e" in fills), ("opera", "Q18,5" in blob), ("parthenon", "#dee2e6" in fills)]
        for nm, hit in sig:
            if hit: land = nm; break
        log("landmark:", land)
        if land and LANDMARK_COUNTRY[land].lower() not in val.lower():
            return await append(LANDMARK_COUNTRY[land])
        return None
    m = re.search(r"youtube\.com/watch\?v=([A-Za-z0-9_-]{6,15})", instr)
    if m:
        vid = m.group(1)
        cur = await ta.input_value()
        wrong = re.findall(r"watch\?v=([A-Za-z0-9_-]{6,15})", cur)
        wrong = [w for w in wrong if w != vid]
        if wrong:
            for w in wrong:
                i = cur.find("watch?v=" + w)
                await del_ranges(page, ta, [(i, i + len("watch?v=" + w))])
        cur = await ta.input_value()
        if f"watch?v={vid}" not in cur:
            await ta.click(); await ta.press("End")
            await ta.type(f"watch?v={vid}&t=4s", delay=150)
        await asyncio.sleep(5)
        st = await state(page)
        return not st["failing"]
    hm = re.search(r"#([0-9a-fA-F]{6})\b", instr)
    if hm and ("hex" in low or "color" in low):
        code = hm.group(1)
        cur = await ta.input_value()
        if code.lower() not in cur.lower():
            await ta.click(); await ta.press("End")
            await ta.type(code, delay=150)
            await asyncio.sleep(5)
            st = await state(page)
            return not st["failing"]
        return True
    return None  # unhandled

async def handle_sacrifice(page, keys, val):
    absent = [k for k in keys if k and k not in val]
    pick = absent[:2] if len(absent) >= 2 else keys[:2]
    log("sacrifice picking:", pick)
    for k in pick:
        try:
            await page.locator(".sacrifice-box .sacrifice-key", has_text=k).first.click()
            await asyncio.sleep(0.4)
        except Exception as e:
            log("sacr click fail", k, e)
    try:
        await page.locator(".sacrifice-box .sacrifice-confirm-btn").click()
    except Exception as e:
        log("sacr confirm fail", e)
    await asyncio.sleep(2)

async def reflex_loop(page, tries=60):
    for i in range(tries):
        st = await page.evaluate("""() => ({
          startTxt: document.querySelector('.reflex-widget button')?.innerText || '',
          hit: !!document.querySelector('.reflex-actions button'),
          token: !!document.querySelector('.token-img')})""")
        if st["token"]:
            log("reflex unlocked"); return True
        if "Start" in st["startTxt"]:
            await page.locator(".reflex-widget button", has_text="Start Target").click()
            await asyncio.sleep(1.0); continue
        if st["hit"]:
            inside = await page.evaluate("""() => {
              const c = document.querySelector('.reflex-canvas');
              if (!c) return false;
              const ctx = c.getContext('2d');
              const img = ctx.getImageData(0, 29, c.width, 28).data;
              let yx=-1, gl=-1, gr=-1;
              for (let x=0;x<c.width;x++) for (let y=0;y<28;y++){
                const o=(y*c.width+x)*4, r=img[o], g=img[o+1], b=img[o+2];
                if (r>200&&g>180&&b<120&&yx<0) yx=x;
                if (r<100&&g>150&&b<120){ if(gl<0) gl=x; gr=x; } }
              return yx>=gl && yx<=gr && gl>=0; }""")
            if inside:
                await page.locator(".reflex-actions button").click()
                await asyncio.sleep(1.2)
            else:
                await asyncio.sleep(0.1)
            continue
        await asyncio.sleep(0.3)
    return False

async def fin_state(page):
    return await page.evaluate("""() => {
      const sec = document.querySelector('.finale');
      if (!sec) return null;
      const out = {header: sec.querySelector('header')?.innerText||'', h2: sec.querySelector('h2')?.innerText||'', p: sec.querySelector('p')?.innerText||''};
      const sig = sec.querySelector('.signal');
      out.signal = sig ? sig.innerText.trim() : '';
      out.launch = !!sec.querySelector('button.launch');
      out.leave = !!sec.querySelector('button.leave');
      out.lit = [...sec.querySelectorAll('.matrix button.lit')].map(b => ({aria: b.getAttribute('aria-label'), n: b.innerText.trim()}));
      return out; }""")

async def play_finale(page):
    for step in range(150):
        fs = await fin_state(page)
        if not fs:
            await asyncio.sleep(0.5); continue
        if fs["launch"]:
            await page.locator("button.launch").click(); await asyncio.sleep(1.0); continue
        if fs["h2"] in TURN_NAMES and fs["signal"]:
            ans = (ARROWS.index(fs["signal"]) + TURN_NAMES.index(fs["h2"])) % 4
            log(f"cue {fs['h2']} {fs['signal']} -> {KEYS[ans]}")
            await page.locator(f'.pad button[aria-label="{KEYS[ans]}"]').click()
            await asyncio.sleep(0.6); continue
        if "Remember the path" in fs["h2"] or (fs["lit"] and "Read from 1 to" in fs["p"]):
            path = []
            for t in sorted(fs["lit"], key=lambda x: int(x["n"]) if x["n"].isdigit() else 99):
                mm = re.search(r"Tile (\d+)", t["aria"] or "")
                if mm: path.append(int(mm.group(1)) - 1)
            log("study path:", path)
            for _ in range(40):
                await asyncio.sleep(0.4)
                f2 = await fin_state(page)
                if f2 and f2["h2"] in ROTS: break
            f2 = await fin_state(page)
            if not f2 or f2["h2"] not in ROTS: continue
            turns = ROTS.index(f2["h2"])
            rev = "Last to first" in (f2["p"] or "")
            seq = [rot(p, turns) for p in path]
            if rev: seq = seq[::-1]
            log("recall:", seq, "turns", turns, "rev", rev)
            for pos in seq:
                await page.locator(f'.matrix button[aria-label="Tile {pos+1}"]').click()
                await asyncio.sleep(0.35)
            await asyncio.sleep(1.2); continue
        if "Out of lives" in fs["h2"]:
            log("finale LOST"); return "lost"
        body = await page.evaluate("document.body.innerText")
        if "BYPASS_CTF" in body or "Slow as a Sloth" in body:
            log("WON!", body[:400]); return "won"
        await asyncio.sleep(0.4)
    return "timeout"

async def main(minutes=50):
    t0 = time.time()
    async with async_playwright() as p:
        browser, ctx, page = await boot(p)
        pw = None
        seeded = False
        while time.time() - t0 < minutes * 60:
            try:
                st = await state(page)
            except Exception as e:
                log("state err", e); await asyncio.sleep(3); continue
            txt = st["text"]
            if "BYPASS_CTF" in txt or "Slow as a Sloth" in txt:
                log("WON:", txt[:600])
                open(f"{SP}/s3flag.txt", "w").write(txt)
                await page.screenshot(path=f"{SP}/s3won.png", full_page=True)
                break
            if st["finaleSection"]:
                log("FINALE")
                res = await play_finale(page)
                log("finale:", res)
                if res == "won":
                    body = await page.evaluate("document.body.innerText")
                    open(f"{SP}/s3flag.txt", "w").write(body)
                break
            if "Game Over" in txt:
                log("GAME OVER:", txt[:120])
                if await page.locator(".retry-btn").count():
                    await page.locator(".retry-btn").click(); await asyncio.sleep(3)
                pw = None; seeded = False
                continue
            if st["hasConfirm"]:
                log("CONFIRM", repr(pw)[:80] if pw else "NO PW")
                if pw:
                    inp = page.locator(".confirm-input")
                    await inp.click()
                    await inp.type(pw, delay=110)
                    await asyncio.sleep(1.5)
                    await page.locator(".confirm-panel button.final-lock-btn").click()
                    await asyncio.sleep(5)
                continue
            if st["hasLock"]:
                val = await page.evaluate("document.querySelector('#entry')?.value")
                pw = val
                log("ALL PASSED — locking. pw len", len(pw or ""))
                log("PW:", repr(pw))
                await page.locator(".final-lock-btn").click()
                await asyncio.sleep(5)
                continue
            val = st["value"] or ""
            # re-check phase right before acting: it may have moved since the state read
            fresh = await state(page)
            if fresh["hasLock"] and not st["hasLock"]:
                st = fresh; txt = fresh["text"]; val = fresh["value"] or ""
            if fresh["hasConfirm"] and not st["hasConfirm"]:
                st = fresh
            if st["hasLock"] and st["failing"]:
                st["failing"] = []
            if not val and not st["totalRules"] and not seeded:
                seeded = True
                log("seeding")
                ta = page.locator("#entry")
                await ta.click(); await ta.type("go", delay=300)
                await asyncio.sleep(6); continue
            if "💩" in val:
                runs = list(re.finditer(r"💩+", val))
                if len(runs) > 1:
                    m = runs[-1]
                    i, j = (m.start(), m.end() - 1) if len(runs) == 1 else (m.start(), m.end())
                    if j > i:
                        ta = page.locator("#entry")
                        await del_ranges(page, ta, [(i, j)])
                        await asyncio.sleep(1.0)
                        continue
            if st["hasSacrifice"] and not st["sacrificeConfirmed"]:
                await handle_sacrifice(page, st["sacrificeKeys"], val); continue
            if await page.evaluate("!!document.querySelector('.reflex-widget')"):
                await reflex_loop(page); await asyncio.sleep(2); continue
            try:
                if st["failing"]:
                    fn, num, card = await save_first_failing_prompt(page)
                    if fn:
                        instr = vlm_read(fn)
                        if len(instr) < 12:
                            from PIL import Image
                            im = Image.open(fn)
                            im.resize((im.width * 3, im.height * 3), Image.LANCZOS).save(fn + ".x3.png")
                            instr = ocr_img(fn + ".x3.png") or instr
                        log(f"{num}: {instr!r}")
                        ta = page.locator("#entry")
                        r = await handle_rule(page, ta, num, instr, val)
                        if r is True:
                            log("rule handled, passed")
                        elif r is False:
                            log("rule attempt failed")
                        else:
                            log("UNHANDLED rule — waiting")
                            await asyncio.sleep(6)
                    else:
                        await asyncio.sleep(5)
                else:
                    await asyncio.sleep(4)
            except Exception as e:
                log("action err:", str(e)[:120])
                await asyncio.sleep(3)
        await page.screenshot(path=f"{SP}/s3w2_end.png", full_page=True)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 50))
