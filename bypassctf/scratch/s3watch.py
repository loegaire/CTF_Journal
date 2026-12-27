import asyncio, json, base64, os, re, sys, random, time

sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch")
from sanity_step import boot
from playwright.async_api import async_playwright

SP = "/home/thinh/ctf/bypassctf/scratch"

def log(*a):
    print(f"[{time.strftime('%H:%M:%S')}]", *a, flush=True)

async def state(page):
    return await page.evaluate("""() => ({
      text: document.body.innerText.replace(/\\n+/g, ' | '),
      value: document.querySelector('#entry')?.value,
      hasLock: !!document.querySelector('.final-lock-banner'),
      hasConfirm: !!document.querySelector('.confirm-input'),
      hasRetry: !!document.querySelector('.retry-btn'),
      totalRules: document.querySelectorAll('.rule-card').length,
      failing: [...document.querySelectorAll('.rule-card')].filter(c => !c.className.includes('passed')).map(c => c.querySelector('.rule-number')?.innerText),
      hasSacrifice: !!document.querySelector('.sacrifice-box'),
      sacrificeConfirmed: !!document.querySelector('.sacrificed-banner'),
      sacrificeKeys: [...document.querySelectorAll('.sacrifice-key')].map(b => b.textContent),
      finaleSection: !!document.querySelector('.finale'),
      finText: document.querySelector('.finale')?.innerText.slice(0, 300) || '',
    })""")

async def delete_poop(page, val, keep=1):
    ta = page.locator("#entry")
    runs = re.findall(r"💩+", val)
    if len(runs) <= keep:
        return False
    # delete the last run entirely if that leaves >=keep poops
    m = None
    for m in re.finditer(r"💩+", val):
        pass
    if not m:
        return False
    cnt = len(m.group())
    if len(runs) - 1 < keep and m.end() - m.start() == len(val):
        pass
    i, j = m.start(), m.end()
    if len(runs) - 1 < keep:
        # only one run; delete all but one char
        j = j - 1
        if j <= i:
            return False
    await ta.evaluate(f"el => {{ el.focus(); el.setSelectionRange({i}, {j}); }}")
    await page.keyboard.press("Backspace")
    await asyncio.sleep(0.8)
    return True

async def handle_sacrifice(page, keys, val):
    # pick 2 letters NOT present in the text
    absent = [k for k in keys if k and k not in val]
    pick = absent[:2] if len(absent) >= 2 else keys[:2]
    log("sacrifice picking:", pick)
    for k in pick:
        btn = page.locator(".sacrifice-box .sacrifice-key", has_text=k).first
        try:
            await btn.click()
            await asyncio.sleep(0.5)
        except Exception as e:
            log("sacrifice click fail", k, e)
    try:
        await page.locator(".sacrifice-box .sacrifice-confirm-btn").click()
    except Exception as e:
        log("sacrifice confirm fail", e)
    await asyncio.sleep(2)

async def handle_reflex(page, log):
    # reflex widget: Start Target -> SSE pos vs target -> Hit Target! x3
    start = page.locator(".reflex-widget button", has_text="Start Target")
    if await start.count():
        log("reflex: clicking Start Target")
        await start.click()
        await asyncio.sleep(1.0)
    # attach an EventSource inside the page to read the stream
    await page.evaluate("""() => {
      if (window.__rs) return;
      window.__reflex = null;
      const m = location.pathname.match(/^.*\\//);
      window.__rs = new EventSource('/sanity/api/reflex/stream/' + (window.__sid || ''));
    }""")
    return

async def reflex_loop(page, log, tries=40):
    for i in range(tries):
        st = await page.evaluate("""() => ({
          hasStart: !!document.querySelector('.reflex-widget button'),
          startTxt: document.querySelector('.reflex-widget button')?.innerText || '',
          hit: !!document.querySelector('.reflex-actions button'),
          token: !!document.querySelector('.token-img'),
        })""")
        if st["token"]:
            log("reflex: unlocked (token shown)")
            return True
        if st["hasStart"] and "Start" in st["startTxt"]:
            await page.locator(".reflex-widget button", has_text="Start Target").click()
            await asyncio.sleep(1.0)
            continue
        if st["hit"]:
            # read canvas-independent stream state via the React fiber? fall back: click and hope
            # read the stream by hooking fetch? simpler: sample canvas pixels for the yellow marker vs green zone
            inside = await page.evaluate("""() => {
              const c = document.querySelector('.reflex-canvas');
              if (!c) return false;
              const ctx = c.getContext('2d');
              const img = ctx.getImageData(0, 29, c.width, 28).data;
              let yellowX = -1, greenL = -1, greenR = -1;
              for (let x = 0; x < c.width; x++) {
                for (let y = 0; y < 28; y++) {
                  const o = (y * c.width + x) * 4;
                  const r = img[o], g = img[o+1], b = img[o+2];
                  if (r > 200 && g > 180 && b < 120) { if (yellowX < 0) yellowX = x; }
                  if (r < 100 && g > 150 && b < 120) { if (greenL < 0) greenL = x; greenR = x; }
                }
              }
              return yellowX >= greenL && yellowX <= greenR && greenL >= 0;
            }""")
            if inside:
                log(f"reflex: hitting ({i})")
                await page.locator(".reflex-actions button").click()
                await asyncio.sleep(1.2)
            else:
                await asyncio.sleep(0.12)
            continue
        await asyncio.sleep(0.3)
    return False

TURN_NAMES = ["Follow", "Turn right 90°", "Opposite", "Turn left 90°"]
ARROWS = ["↑", "→", "↓", "←"]
KEYS = ["ArrowUp", "ArrowRight", "ArrowDown", "ArrowLeft"]
ROTS = ["No rotation", "Rotate 90° clockwise", "Rotate 180°", "Rotate 90° counterclockwise"]

def rot(i, turns):
    r, c = divmod(i, 3)
    if turns == 0:
        return i
    if turns == 1:
        return c * 3 + (2 - r)
    if turns == 2:
        return (2 - r) * 3 + (2 - c)
    if turns == 3:
        return (2 - c) * 3 + r
    return i

async def fin_state(page):
    return await page.evaluate("""() => {
      const sec = document.querySelector('.finale');
      if (!sec) return null;
      const out = {header: sec.querySelector('header')?.innerText || '', h2: sec.querySelector('h2')?.innerText || '', small: sec.querySelector('small')?.innerText || '', p: sec.querySelector('p')?.innerText || ''};
      const sig = sec.querySelector('.signal');
      out.signal = sig ? sig.innerText.trim() : '';
      out.launch = !!sec.querySelector('button.launch');
      out.leave = !!sec.querySelector('button.leave');
      const pad = [...sec.querySelectorAll('.pad button')].map(b => ({label: b.getAttribute('aria-label'), text: b.innerText.trim()}));
      out.pad = pad;
      const lit = [...sec.querySelectorAll('.matrix button.lit')].map(b => ({aria: b.getAttribute('aria-label'), n: b.innerText.trim()}));
      out.lit = lit;
      out.matrix = [...sec.querySelectorAll('.matrix button')].map(b => b.getAttribute('aria-label'));
      out.fuse = !!sec.querySelector('.fuse');
      return out;
    }""")

async def play_finale(page, log):
    for step in range(120):
        fs = await fin_state(page)
        if not fs:
            return "no-finale"
        hdr = fs["header"]
        if "PRACTICE" in hdr and fs["leave"]:
            pass  # play practice too
        if fs["launch"]:
            await page.locator("button.launch").click()
            log("finale: launched round")
            await asyncio.sleep(1.0)
            continue
        if fs["h2"] in TURN_NAMES and fs["signal"]:
            ans = (ARROWS.index(fs["signal"]) + TURN_NAMES.index(fs["h2"])) % 4
            label = KEYS[ans]
            log(f"finale cue: {fs['h2']} {fs['signal']} -> {label}")
            await page.locator(f".pad button[aria-label={label!r}]".replace("'", '"')).click()
            await asyncio.sleep(0.6)
            continue
        if "Remember the path" in fs["h2"] or (fs["lit"] and "Read from 1 to" in fs["p"]):
            # study: read path order
            path = []
            for t in sorted(fs["lit"], key=lambda x: int(x["n"]) if x["n"].isdigit() else 99):
                m = re.search(r"Tile (\d+)", t["aria"] or "")
                if m:
                    path.append(int(m.group(1)) - 1)
            ms = 1500
            log(f"finale study: path={path}")
            # wait for recall phase (h2 becomes rotation text)
            for _ in range(40):
                await asyncio.sleep(0.4)
                fs2 = await fin_state(page)
                if fs2 and fs2["h2"] in ROTS:
                    break
            fs2 = await fin_state(page)
            if not fs2 or fs2["h2"] not in ROTS:
                continue
            turns = ROTS.index(fs2["h2"])
            rev = "Last to first" in (fs2["p"] or "")
            seq = [rot(p, turns) for p in path]
            if rev:
                seq = seq[::-1]
            log(f"finale recall: turns={turns} rev={rev} seq={seq}")
            for pos in seq:
                await page.locator(f'.matrix button[aria-label="Tile {pos+1}"]').click()
                await asyncio.sleep(0.35)
            await asyncio.sleep(1.2)
            continue
        if "Practice cleared" in fs["h2"] or "won" in fs["h2"].lower():
            log("finale practice cleared:", fs["h2"])
            if fs["leave"]:
                await page.locator("button.leave").click()
                await asyncio.sleep(2)
                return "practice-done"
            continue
        if "Out of lives" in fs["h2"]:
            log("finale LOST")
            return "lost"
        txt = (await page.evaluate("document.querySelector('.finale')?.innerText || ''"))
        if "VERIFICATION" in txt.upper() or "BYPASS" in txt.upper():
            log("FLAG TEXT:", txt[:500])
            return "won"
        await asyncio.sleep(0.5)
    return "timeout"

async def main(minutes=58):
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
            if "Slow as a Sloth" in txt or "BYPASS_CTF" in txt:
                log("WON MODAL:", txt[:800])
                await page.screenshot(path=f"{SP}/s3won.png", full_page=True)
                open(f"{SP}/s3flag.txt", "w").write(txt)
                break
            if st["finaleSection"]:
                log("FINALE UI:", st["finText"][:200])
                await page.screenshot(path=f"{SP}/s3finale.png", full_page=True)
                cookies = await ctx.cookies()
                json.dump(cookies, open(f"{SP}/s3cookies.json", "w"))
                res = await play_finale(page, log)
                log("finale result:", res)
                await page.screenshot(path=f"{SP}/s3finale_end.png", full_page=True)
                body = await page.evaluate("document.body.innerText")
                log("BODY:", body[:800])
                break
            if "Game Over" in txt:
                log("GAME OVER:", txt[:150])
                btn = page.locator(".retry-btn")
                if await btn.count():
                    await btn.click(); await asyncio.sleep(3)
                pw = None
                seeded = False
                continue
            if st["hasConfirm"]:
                log("CONFIRM phase", st.get("confirmTimer", ""))
                if not pw:
                    log("NO PASSWORD!"); break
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
                log("ALL PASSED. password len", len(pw or ""))
                log("PASSWORD:", repr(pw))
                await page.locator(".final-lock-btn").click()
                await asyncio.sleep(5)
                continue
            val = st["value"] or ""
            if not val and not st["totalRules"] and not seeded:
                seeded = True
                log("seed typing to start the round")
                ta = page.locator("#entry")
                await ta.click()
                await ta.type("go", delay=300)
                await asyncio.sleep(6)
                continue
            changed = False
            if "💩" in val:
                changed = await delete_poop(page, val)
                if changed:
                    await asyncio.sleep(1.5)
                    val = await page.evaluate("document.querySelector('#entry')?.value") or val
            if st["hasSacrifice"] and not st["sacrificeConfirmed"]:
                log("sacrifice box found, keys:", st["sacrificeKeys"], "val len", len(val))
                await handle_sacrifice(page, st["sacrificeKeys"], val)
                await asyncio.sleep(3)
                continue
            has_reflex = await page.evaluate("!!document.querySelector('.reflex-widget')")
            if has_reflex:
                ok = await reflex_loop(page, log)
                log("reflex loop done:", ok)
                await asyncio.sleep(2)
                continue
            if not changed:
                log(f"waiting: failing={st['failing']} len={len(val)} poop={val.count('💩')}")
            await asyncio.sleep(4)
        await page.screenshot(path=f"{SP}/s3watch_end.png", full_page=True)
        st = await state(page)
        log("END:", st["text"][:300])
        json.dump({"pw": pw}, open(f"{SP}/s3pw.json", "w"))
        await browser.close()

if __name__ == "__main__":
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 58
    asyncio.run(main(m))
