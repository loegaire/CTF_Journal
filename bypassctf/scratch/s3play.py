import asyncio, json, base64, os, re, sys, random, time

sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch")
from sanity_step import boot, save_rules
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
    if not res:
        return ""
    return " ".join(x[1] for x in res)

MONTHS = ["January","February","March","April","May","June","July","August","September","October","November","December"]
MODS = ["jasuskixd","devjr","Preacher","itsover69","Jack_Sparrow","4NSH_007"]
CURRENCY = "₾₮₭֏៛؋⃀ƒ₹₩₪₫₴₦₲₵₡₱฿₺₼₽₸"
ELEM2 = {"He","Li","Be","Ne","Na","Mg","Al","Si","Cl","Ar","Ca","Sc","Ti","Cr","Mn","Fe","Co","Ni","Cu","Zn","Ga","Ge","As","Se","Br","Kr","Rb","Sr","Zr","Nb","Mo","Ru","Rh","Pd","Ag","Cd","In","Sn","Sb","Te","Xe","Cs","Ba","La","Ce","Pr","Nd","Pm","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu","Hf","Ta","W","Re","Os","Ir","Pt","Au","Hg","Tl","Pb","Bi","Po","At","Rn","Fr","Ra","Ac","Th","Pa","Np","Pu","Am","Cm","Bk","Cf","Es","Fm","Md","No","Lr","Rf","Db","Sg","Bh","Hs","Mt","Ds","Rg","Cn","Nh","Fl","Mc","Lv","Ts","Og"}
ROMVAL = {"I":1,"II":2,"III":3,"IV":4,"V":5,"VI":6,"VII":7,"VIII":8,"IX":9,"X":10,"XL":40,"L":50,"XC":90,"C":100,"CD":400,"D":500,"CM":900,"M":1000}
LANDMARK_COUNTRY = {"torii":"Japan","eiffel":"France","christ":"Brazil","pyramids":"Egypt","colosseum":"Italy","opera":"Australia","fjord":"Norway","taj":"India","chichen":"Mexico","parthenon":"Greece","cntower":"Canada","bigben":"United Kingdom"}

def log(*a):
    print(f"[{time.strftime('%H:%M:%S')}]", *a, flush=True)

def roman_tokens(text):
    return re.findall(r"[IVXLCDM]+", text)

def roman_product(text):
    p = 1
    for t in roman_tokens(text):
        p *= ROMVAL.get(t, 1)
    return p

def roman_factorization(n):
    vals = sorted(ROMVAL.values(), reverse=True)
    best = None
    def rec(rem, acc, seq):
        nonlocal best
        if best and len(seq) >= len(best):
            return
        if rem == 1:
            best = seq[:]
            return
        for v in vals:
            if rem % v == 0 and v <= rem:
                seq.append(v)
                rec(rem // v, acc, seq)
                seq.pop()
    rec(n, [], [])
    if best is None:
        return None
    val2tok = {v: k for k, v in ROMVAL.items()}
    return "".join(val2tok[v] for v in best)

def digit_sum(text):
    return sum(int(c) for c in text if c.isdigit())

async def slow_type(page, ta, s):
    for i in range(0, len(s), 6):
        chunk = s[i:i+6]
        await ta.type(chunk, delay=random.uniform(200, 340))
        await asyncio.sleep(random.uniform(1.2, 2.4))

async def delete_sub(page, ta, sub):
    val = await ta.input_value()
    i = val.find(sub)
    if i < 0:
        return False
    await ta.evaluate(f"el => {{ el.focus(); el.setSelectionRange({i}, {i+len(sub)}); }}")
    await page.keyboard.press("Backspace")
    await asyncio.sleep(0.6)
    return True

async def save_rule_prompts(page):
    os.makedirs(f"{SP}/s3rules", exist_ok=True)
    cards = await page.query_selector_all(".rule-card")
    out = []
    for idx, card in enumerate(cards):
        cls = await card.get_attribute("class") or ""
        num = await card.query_selector(".rule-number")
        numtxt = (await num.inner_text()) if num else f"card{idx}"
        img = await card.query_selector(".rule-prompt-img")
        fn = None
        if img:
            src = await img.get_attribute("src")
            if src and src.startswith("data:"):
                hdr, b64 = src.split(",", 1)
                fn = f"{SP}/s3rules/{numtxt.replace(' ', '')}_{idx}.png"
                open(fn, "wb").write(base64.b64decode(b64))
        cap = await card.query_selector(".captcha-img")
        capfn = None
        capsrc = None
        if cap:
            capsrc = await cap.get_attribute("src")
            if capsrc:
                try:
                    resp = await page.context.request.get(capsrc)
                    capfn = f"{SP}/s3captcha_{numtxt.replace(' ', '')}.png"
                    open(capfn, "wb").write(await resp.body())
                except Exception as e:
                    log("captcha dl fail", e)
        svg = await card.query_selector("svg.country-svg")
        land = None
        if svg:
            data = await svg.evaluate("""svg => {
              const out = {fills: [], texts: [], transforms: [], tags: []};
              svg.querySelectorAll('*').forEach(el => {
                const f = el.getAttribute && el.getAttribute('fill');
                if (f) out.fills.push(f);
                if (el.tagName === 'text') out.texts.push(el.textContent);
                if (el.tagName === 'g' && el.getAttribute('transform')) out.transforms.push(el.getAttribute('transform'));
              });
              return out;
            }""")
            land = data
        out.append({"num": numtxt, "passed": "passed" in cls, "prompt": fn, "captcha": capfn, "country": land})
    return out

def identify_landmark(cdata):
    if not cdata:
        return None
    fills = " ".join(cdata.get("fills") or [])
    tr = " ".join(cdata.get("transforms") or [])
    sig = [
        ("cntower", "ellipse" in str(cdata)),
        ("bigben", "#fefae0" in fills),
        ("chichen", "#ddb892" in fills and "#b08968" in fills),
        ("colosseum", "#7f5539" in fills),
        ("taj", "Q50,2" in str(cdata) or "#adb5bd" in fills and "Q" in str(cdata)),
        ("christ", "#2d6a4f" in fills),
        ("fjord", "#457b9d" in fills and "#1d3557" in fills),
        ("torii", "#d90429" in fills),
        ("eiffel", "#3d405b" in fills),
        ("pyramids", "#e7b15e" in fills),
        ("opera", "Q18,5" in str(cdata)),
        ("parthenon", "#dee2e6" in fills),
    ]
    for name, hit in sig:
        if hit:
            return name
    return None

def plan_for_rule(text, instr):
    """Return (action, arg). action: type|delete|captcha|country|sacrifice|reflex|manual"""
    low = instr.lower()
    n = len(text)
    has_upper = any(c.isupper() for c in text)
    has_special = any(not c.isalnum() and c not in CURRENCY and c not in "💩🐛🌖" for c in text)
    has_month = any(m.lower() in text.lower() for m in MONTHS)
    has_cur = any(c in text for c in CURRENCY)
    has_mod = any(m.lower() in text.lower() for m in MODS)
    has_elem = any(e.lower() in text.lower() for e in ELEM2)
    has_moon = "🌖" in text or "🌗" in text or "🌘" in text or "🌙" in text or "🌕" in text or "phem" in text
    m = re.search(r"at least (\d+) characters", low)
    if m:
        need = int(m.group(1))
        if n < need:
            return ("type", "SanityCheck2026"[:need - n])
        return (None, "len ok")
    if "uppercase" in low:
        return (None, "ok") if has_upper else ("type", "AB")
    if "special character" in low:
        return (None, "ok") if has_special else ("type", "!")
    if "month" in low:
        return (None, "ok") if has_month else ("type", "June")
    if "wordle" in low:
        return ("type", "react")
    if "periodic table" in low:
        return (None, "ok") if has_elem else ("type", "Xe")
    if "moon" in low:
        return (None, "ok") if has_moon else ("type", "🌖")
    if "roman numerals" in low and "multiply" in low:
        mm = re.search(r"multiply to (\d+)", low)
        tgt = int(mm.group(1))
        cur = roman_product(text)
        if cur == tgt:
            return (None, f"roman product {tgt} ok")
        if cur == 1:
            f = roman_factorization(tgt)
            return ("type", f) if f else ("manual", "roman factorization failed")
        # try append quotient token
        if tgt % cur == 0:
            q = tgt // cur
            tok = {v: k for k, v in ROMVAL.items()}.get(q)
            if tok:
                return ("type", tok)
        # delete roman runs then re-add
        toks = roman_tokens(text)
        return ("delete", toks[-1] if toks else None, f"product {cur} vs {tgt}")
    if "roman numeral" in low:
        return (None, "ok") if roman_tokens(text) else ("type", "V")
    if "add up to" in low:
        mm = re.search(r"add up to (\d+)", low)
        tgt = int(mm.group(1))
        cur = digit_sum(text)
        if cur == tgt:
            return (None, f"digit sum {tgt} ok")
        if cur < tgt:
            diff = tgt - cur
            s = "9" * (diff // 9) + (str(diff % 9) if diff % 9 else "")
            return ("type", s)
        return ("delete-digit", tgt, f"sum {cur} vs {tgt}")
    if "currency" in low:
        return (None, "ok") if has_cur else ("type", "₸")
    if "moderator" in low:
        return (None, "ok") if has_mod else ("type", "Preacher")
    if "captcha" in low:
        return ("captcha", None)
    if "country" in low:
        return ("country", None)
    if "sacrifice" in low or "sacrific" in low:
        return ("sacrifice", None)
    if "reflex" in low or "hit" in low:
        return ("reflex", None)
    if "unscramble" in low or "anagram" in low:
        return ("manual", "anagram: " + instr)
    if "youtube" in low or "video" in low:
        return ("manual", "video rule: " + instr)
    if "hex" in low or "color" in low:
        return ("manual", "hex rule: " + instr)
    if "clock" in low or "time" in low:
        return ("manual", "time rule: " + instr)
    if "chess" in low or "fen" in low:
        return ("manual", "chess rule: " + instr)
    return ("manual", instr)

async def state(page):
    return await page.evaluate("""() => ({
      text: document.body.innerText.replace(/\\n+/g, ' | '),
      value: document.querySelector('#entry')?.value,
      hasLock: !!document.querySelector('.final-lock-banner'),
      hasRetry: !!document.querySelector('.retry-btn'),
      hasConfirm: !!document.querySelector('.confirm-input'),
      confirmTimer: document.querySelector('.confirm-timer')?.innerText || '',
      rules: [...document.querySelectorAll('.rule-card')].map(c => ({
        id: c.querySelector('.rule-number')?.innerText,
        passed: c.className.includes('passed'),
      })),
    })""")

async def main(max_steps=40):
    async with async_playwright() as p:
        browser, ctx, page = await boot(p)
        pw = None
        for step in range(max_steps):
            st = await state(page)
            txt = st["text"]
            if "Game Over" in txt:
                log("GAME OVER:", txt[:120])
                btn = page.locator(".retry-btn")
                if await btn.count():
                    await btn.click()
                    await asyncio.sleep(3)
                pw = None
                continue
            if st["hasConfirm"]:
                log("CONFIRM phase, timer", st["confirmTimer"])
                if not pw:
                    log("NO PASSWORD SAVED!"); break
                inp = page.locator(".confirm-input")
                await inp.click()
                await inp.type(pw, delay=90)
                await asyncio.sleep(1)
                await page.locator(".confirm-panel button.final-lock-btn").click()
                await asyncio.sleep(4)
                st2 = await state(page)
                log("after confirm:", st2["text"][:200])
                if "finale" in st2["text"].lower() or "practice" in st2["text"].lower():
                    log("FINALE reached — dumping")
                    await page.screenshot(path=f"{SP}/s3finale.png", full_page=True)
                    print(await page.evaluate("document.body.innerText"))
                continue
            if st["hasLock"]:
                log("ALL PASSED — locking in")
                val = await page.evaluate("document.querySelector('#entry')?.value")
                pw = val
                log("password:", repr(pw))
                await page.locator(".final-lock-btn").click()
                await asyncio.sleep(4)
                continue
            val = st["value"] or ""
            log(f"step {step} len={len(val)} failing={[r['id'] for r in st['rules'] if not r['passed']]}")
            cards = await save_rule_prompts(page)
            acted = False
            for c in cards:
                if c["passed"] or not c["prompt"]:
                    continue
                instr = ocr_img(c["prompt"])
                instr3 = instr
                if len(instr) < 8:
                    from PIL import Image
                    im = Image.open(c["prompt"])
                    im.resize((im.width*3, im.height*3), Image.LANCZOS).save(c["prompt"] + ".x3.png")
                    instr3 = ocr_img(c["prompt"] + ".x3.png")
                instr = instr3 or instr
                log("rule", c["num"], ":", instr)
                action, arg, *rest = plan_for_rule(val, instr) + (None,) if False else (*plan_for_rule(val, instr), None)
                if action == "type" and arg:
                    ta = page.locator("#entry")
                    await ta.click()
                    await slow_type(page, ta, arg)
                    acted = True
                elif action == "delete" and arg:
                    ok = await delete_sub(page, page.locator("#entry"), arg)
                    acted = ok
                elif action == "delete-digit":
                    tgt = arg
                    cur = digit_sum(val)
                    diff = cur - tgt
                    # delete digits from the end until sum fits
                    m = re.search(r"\d+$", val)
                    while diff > 0 and val:
                        m = re.search(r"\d", val[::-1])
                        if not m:
                            break
                        idx = len(val) - 1 - m.start()
                        d = int(val[idx])
                        await delete_sub(page, page.locator("#entry"), val[idx])
                        val = val[:idx] + val[idx+1:]
                        diff -= d
                        await asyncio.sleep(1.0)
                    acted = True
                elif action == "captcha":
                    if c["captcha"]:
                        code = ocr_img(c["captcha"])
                        log("captcha OCR:", repr(code))
                        code = re.sub(r"[^A-Za-z0-9]", "", code)
                        if code:
                            ta = page.locator("#entry")
                            await ta.click()
                            await slow_type(page, ta, code)
                            acted = True
                        else:
                            # refresh captcha: the icon-btn in this card
                            card_el = (await page.query_selector_all(".rule-card"))
                            log("captcha OCR empty, need manual/refresh")
                    else:
                        log("no captcha file")
                elif action == "country":
                    land = identify_landmark(c["country"])
                    log("landmark:", land)
                    if land:
                        ta = page.locator("#entry")
                        await ta.click()
                        await slow_type(page, ta, LANDMARK_COUNTRY[land])
                        acted = True
                elif action == "sacrifice":
                    card_el = await page.query_selector_all(".rule-card")
                    log("SACRIFICE rule — needs manual handling", instr)
                elif action == "reflex":
                    log("REFLEX rule — needs manual handling", instr)
                else:
                    log("MANUAL rule:", c["num"], instr, json.dumps(c["country"])[:200] if c["country"] else "")
                if acted:
                    await asyncio.sleep(5)
                    break
            if not acted:
                log("no action taken this step; waiting")
                await asyncio.sleep(5)
        await page.screenshot(path=f"{SP}/s3play_end.png", full_page=True)
        st = await state(page)
        log("FINAL:", st["text"][:400])
        await browser.close()

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    asyncio.run(main(n))
