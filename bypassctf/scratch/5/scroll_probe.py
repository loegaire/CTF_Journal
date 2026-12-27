import asyncio, json, sys, time
sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch")
from playwright.async_api import async_playwright

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
OUT = "/home/thinh/ctf/bypassctf/scratch/5/scrollprobe"

def log(*a):
    print(f"[{time.strftime('%H:%M:%S')}]", *a, flush=True)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled", "--ignore-certificate-errors",
                  "--autoplay-policy=no-user-gesture-required"])
        ctx = await browser.new_context(viewport={"width": 1366, "height": 900}, locale="en-US",
            user_agent=UA, ignore_https_errors=True)
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        ck = []
        for c in json.load(open("/home/thinh/ctf/bypassctf/dumps/session_cookies_auth.json")):
            ck.append({"name": c["name"], "value": c["value"], "domain": c["domain"], "path": c.get("path", "/"),
                       "httpOnly": c.get("name") == "session"})
        await ctx.add_cookies(ck)
        page = await ctx.new_page()
        reqs = []
        page.on("request", lambda r: reqs.append(("REQ", r.method, r.url, r.resource_type)))
        page.on("response", lambda r: reqs.append(("RES", r.status, r.url)))
        page.on("console", lambda m: reqs.append(("CONSOLE", m.type, m.text[:300])))
        page.on("pageerror", lambda e: reqs.append(("PAGEERROR", str(e)[:300])))

        log("goto /challenges")
        resp = await page.goto("https://bypassctf.isdf.tech/challenges", wait_until="domcontentloaded", timeout=90000)
        log("status", resp.status if resp else None, "url", page.url)
        await asyncio.sleep(5)
        log("title", await page.title())

        # wait for challenges loaded
        for _ in range(20):
            n = await page.evaluate("document.querySelectorAll('button.challenge-button').length")
            if n > 0: break
            await asyncio.sleep(1)
        n = await page.evaluate("document.querySelectorAll('button.challenge-button').length")
        log("challenge buttons", n)

        st = await page.evaluate("""() => ({
            ls: Object.assign({}, localStorage), ss: Object.assign({}, sessionStorage),
            signals: [...document.querySelectorAll('.signal-audio')].map(b => ({
                text: b.textContent, pressed: b.getAttribute('aria-pressed'), where: b.parentElement?.className,
                rect: b.getBoundingClientRect().toJSON()
            })),
            scrollH: document.documentElement.scrollHeight, innerH: innerHeight, y: scrollY
        })""")
        log("state", json.dumps(st, default=str)[:1500])

        # capture initial mutations setup
        await page.evaluate("""() => {
            window.__mut = [];
            window.__mob = new MutationObserver(ms => {
                for (const m of ms) {
                    if (m.type === 'childList') for (const a of m.addedNodes) if (a.nodeType === 1) window.__mut.push(['add', a.tagName, a.className && a.className.baseVal !== undefined ? a.className.baseVal : a.className]);
                    if (m.type === 'attributes' && m.target.getAttribute && m.target.className && String(m.target.className).includes && String(m.target.className).includes('signal')) window.__mut.push(['attr', m.target.tagName, m.attributeName]);
                }
            });
            window.__mob.observe(document.documentElement, {childList: true, subtree: true, attributes: true});
        }""")
        i0 = len(reqs)
        # Scroll down then up repeatedly; also wheel events
        for i in range(3):
            await page.mouse.wheel(0, 1200)
            await asyncio.sleep(0.4)
        await page.evaluate("scrollTo(0, document.documentElement.scrollHeight)")
        await asyncio.sleep(0.6)
        await page.evaluate("scrollTo(0, 0)")
        await asyncio.sleep(0.6)
        for i in range(5):
            await page.keyboard.press("ArrowDown")
            await asyncio.sleep(0.2)
        for i in range(5):
            await page.keyboard.press("ArrowUp")
            await asyncio.sleep(0.2)
        await asyncio.sleep(0.5)
        muts = await page.evaluate("window.__mut.filter(m => m[0]==='add' || String(m[2]).includes('signal'))")
        log("mutations during scroll", len(muts), json.dumps(muts[:20], default=str))
        log("requests during scroll", json.dumps([r for r in reqs[i0:] if r[0] in ('REQ','RES','PAGEERROR','CONSOLE')][:30], default=str))

        # click the top sound button
        await page.evaluate("""() => { const b = document.querySelector('.signal-audio'); if (b) b.click(); }""")
        await asyncio.sleep(0.6)
        st2 = await page.evaluate("""() => ({
            ls: Object.assign({}, localStorage),
            signals: [...document.querySelectorAll('.signal-audio')].map(b => ({text: b.textContent, pressed: b.getAttribute('aria-pressed'), parent: b.parentElement?.className}))
        })""")
        log("after top sound click", json.dumps(st2, default=str)[:800])

        # open challenge 5
        log("open challenge 5")
        await page.evaluate("""() => {
            const btns = [...document.querySelectorAll('button.challenge-button')];
            const b = btns.find(x => x.value === '5') || btns.find(x => x.textContent.includes('Residual Signal'));
            if (b) b.click();
        }""")
        await asyncio.sleep(2.5)
        i1 = len(reqs)
        modal = await page.evaluate("""() => {
            const w = document.querySelector('#challenge-window');
            const desc = w?.querySelector('.challenge-desc');
            const sig = [...(w?.querySelectorAll('.signal-audio') || [])].map(b => ({text: b.textContent, pressed: b.getAttribute('aria-pressed'), parent: b.parentElement?.className, rect: b.getBoundingClientRect().toJSON()}));
            // find scrollable elements inside modal and page
            const scrollers = [];
            const all = [...(w ? w.querySelectorAll('*') : [])];
            for (const e of all) {
                const cs = getComputedStyle(e);
                if (/(auto|scroll)/.test(cs.overflowY) && e.scrollHeight > e.clientHeight + 4)
                    scrollers.push({tag: e.tagName, cls: String(e.className).slice(0,60), sh: e.scrollHeight, ch: e.clientHeight});
            }
            return {html: (desc?.innerText || '').slice(0,200), sig, scrollers, modalClass: w?.className,
                    bodyOverflow: getComputedStyle(document.body).overflow,
                    modalY: w?.querySelector('.modal-dialog')?.getBoundingClientRect().toJSON()};
        }""")
        log("modal state", json.dumps(modal, default=str)[:1500])
        await page.screenshot(path=OUT + "_modal.png")

        # try scrolling inside the modal both directions via wheel over modal
        await page.mouse.move(683, 450)
        await page.evaluate("""() => { window.__mut2 = []; const w = document.querySelector('#challenge-window');
            for (const e of w ? w.querySelectorAll('*') : []) {
                if (/(auto|scroll)/.test(getComputedStyle(e).overflowY)) { e.scrollTop = e.scrollHeight; }
            }
            window.scrollTo(0, document.documentElement.scrollHeight);
        }""")
        await asyncio.sleep(0.5)
        for i in range(4):
            await page.mouse.wheel(0, -400)
            await asyncio.sleep(0.3)
        for i in range(4):
            await page.mouse.wheel(0, 400)
            await asyncio.sleep(0.3)
        await page.screenshot(path=OUT + "_modal_after.png")
        after = await page.evaluate("""() => ({
            y: scrollY, modalScrollTops: [...document.querySelectorAll('#challenge-window *')].filter(e=>e.scrollTop).map(e=>[e.tagName, e.className, e.scrollTop]),
            ls: Object.assign({}, localStorage), ss: Object.assign({}, sessionStorage)
        })""")
        log("after modal scroll", json.dumps(after, default=str)[:800])
        log("requests after modal open", json.dumps([r for r in reqs[i1:] if r[0] in ('REQ','RES')][:40], default=str))

        # dump all non-asset requests
        interesting = [r for r in reqs if r[0] in ('REQ','RES') and not any(x in r[2] for x in ('.js', '.css', '.png', '.webp', '.jpg', '.woff', '.svg', '.ico', '.mp3'))]
        log("interesting traffic", json.dumps(interesting[:40], default=str))
        json.dump(reqs, open(OUT + "_reqs.json", "w"), default=str)
        await browser.close()

try:
    asyncio.run(main())
except Exception as e:
    import traceback; traceback.print_exc()
