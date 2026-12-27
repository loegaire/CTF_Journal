import asyncio, json, sys, time
from playwright.async_api import async_playwright

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
def log(*a): print(f"[{time.strftime('%H:%M:%S')}]", *a, flush=True)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled", "--ignore-certificate-errors",
                  "--autoplay-policy=no-user-gesture-required"])
        ctx = await browser.new_context(viewport={"width": 1366, "height": 900}, locale="en-US", user_agent=UA, ignore_https_errors=True)
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        # instrument audio
        await ctx.add_init_script("""
            (() => {
              window.__audioLog = [];
              const oac = window.AudioContext || window.webkitAudioContext;
              if (oac) {
                const origCreate = oac.prototype.createBufferSource;
                oac.prototype.createBufferSource = function() {
                  const s = origCreate.call(this);
                  const origStart = s.start.bind(s);
                  s.start = function(...a) {
                    let dur = null;
                    try { dur = s.buffer && s.buffer.duration; } catch(e) {}
                    window.__audioLog.push(['bufsrc.start', dur, performance.now()]);
                    return origStart(...a);
                  };
                  return s;
                };
                const origDecode = oac.prototype.decodeAudioData;
                oac.prototype.decodeAudioData = function(...a) {
                  window.__audioLog.push(['decodeAudioData', performance.now()]);
                  return origDecode.apply(this, a);
                };
              }
              const origPlay = HTMLMediaElement.prototype.play;
              HTMLMediaElement.prototype.play = function() {
                window.__audioLog.push(['media.play', this.tagName, this.currentSrc || this.src, this.currentTime]);
                return origPlay.apply(this, arguments);
              };
            })();
        """)
        ck = []
        for c in json.load(open("/home/thinh/ctf/bypassctf/dumps/session_cookies_auth.json")):
            ck.append({"name": c["name"], "value": c["value"], "domain": c["domain"], "path": c.get("path", "/"), "httpOnly": c.get("name") == "session"})
        await ctx.add_cookies(ck)
        page = await ctx.new_page()
        reqs = []
        page.on("request", lambda r: reqs.append((r.method, r.url)))
        await page.goto("https://bypassctf.isdf.tech/challenges", wait_until="domcontentloaded", timeout=90000)
        for _ in range(25):
            n = await page.evaluate("document.querySelectorAll('button.challenge-button').length")
            if n > 0: break
            await asyncio.sleep(1)
        log("buttons", n)
        await asyncio.sleep(2)
        # wheel past top and bottom
        for sym, n_ in [("0", 1), ("bottom", 1)]:
            pass
        await page.mouse.move(683, 500)
        # scroll to bottom then overscroll
        await page.evaluate("scrollTo(0, document.documentElement.scrollHeight)")
        await asyncio.sleep(0.4)
        for _ in range(3): await page.mouse.wheel(0, 800); await asyncio.sleep(0.2)
        for _ in range(3): await page.mouse.wheel(0, -800); await asyncio.sleep(0.2)
        await page.evaluate("scrollTo(0, 0)")
        await asyncio.sleep(0.3)
        for _ in range(3): await page.mouse.wheel(0, -400); await asyncio.sleep(0.2)
        log("after overscroll: scrollY", await page.evaluate("scrollY"), "audioLog", await page.evaluate("window.__audioLog"))

        # open challenge 5
        await page.evaluate("""() => { const b=[...document.querySelectorAll('button.challenge-button')].find(x=>x.value==='5'); b && b.click(); }""")
        for i in range(25):
            await asyncio.sleep(1)
            cls = await page.evaluate("document.querySelector('#challenge-window')?.className")
            if cls and 'show' in cls: break
        log("modal", cls)
        await asyncio.sleep(1)
        info = await page.evaluate("""() => ({
            sigs: [...document.querySelectorAll('.signal-audio')].map(b=>({text:b.textContent, pressed:b.getAttribute('aria-pressed'), parent:b.parentElement?.className, rect:b.getBoundingClientRect().toJSON()})),
            modalSigs: [...document.querySelectorAll('#challenge-window .signal-audio')].length,
        })""")
        log("signal buttons", json.dumps(info, default=str)[:800])

        # try scroll wheel while modal open
        await page.mouse.move(683, 450)
        for _ in range(5): await page.mouse.wheel(0, 600); await asyncio.sleep(0.15)
        for _ in range(5): await page.mouse.wheel(0, -600); await asyncio.sleep(0.15)
        y = await page.evaluate("scrollY")
        log("scrollY after modal wheels", y)
        # keyboard arrows/space/PageUp/Down while modal open
        for k in ["ArrowUp", "ArrowDown", "PageUp", "PageDown", "Home", "End", "Space"]:
            await page.keyboard.press(k)
            await asyncio.sleep(0.15)
        log("audio after keys", await page.evaluate("window.__audioLog"))

        # click the modal sound button then top button
        # top button is behind modal; click via JS
        await page.evaluate("document.querySelector('#challenge-window .signal-audio')?.click()")
        await asyncio.sleep(0.5)
        await page.evaluate("document.querySelector('.jumbotron .signal-audio')?.click()")
        await asyncio.sleep(0.5)
        st = await page.evaluate("""() => ({
            ls: Object.assign({}, localStorage), ss: Object.assign({}, sessionStorage),
            sigs: [...document.querySelectorAll('.signal-audio')].map(b=>({text:b.textContent, pressed:b.getAttribute('aria-pressed'), parent:b.parentElement?.className})),
            audio: window.__audioLog.slice(-12)
        })""")
        log("after toggles", json.dumps(st, default=str)[:1500])
        await page.screenshot(path="/home/thinh/ctf/bypassctf/scratch/5/scrollprobe2_modal.png")
        # check requests beyond API
        interesting = [u for m,u in reqs if '/api/' in u and '/challenges/5' not in u]
        log("other api reqs", interesting[:20])
        await browser.close()

try:
    asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc()
