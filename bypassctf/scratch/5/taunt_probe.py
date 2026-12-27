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
        ck = []
        for c in json.load(open("/home/thinh/ctf/bypassctf/dumps/session_cookies_auth.json")):
            ck.append({"name": c["name"], "value": c["value"], "domain": c["domain"], "path": c.get("path", "/"), "httpOnly": c.get("name") == "session"})
        await ctx.add_cookies(ck)
        page = await ctx.new_page()
        bodies = []
        async def on_resp(r):
            try:
                if "/api/v1/challenges" in r.url and r.status == 200:
                    bodies.append((r.url, await r.text()))
            except Exception:
                pass
        page.on("response", lambda r: asyncio.create_task(on_resp(r)))
        reqs = []
        page.on("request", lambda r: reqs.append((r.method, r.url)))
        await page.goto("https://bypassctf.isdf.tech/challenges", wait_until="domcontentloaded", timeout=90000)
        for _ in range(25):
            n = await page.evaluate("document.querySelectorAll('button.challenge-button').length")
            if n > 0: break
            await asyncio.sleep(1)
        log("buttons", n, "alpine", await page.evaluate("typeof window.Alpine"))
        await asyncio.sleep(2)
        # open challenge 5
        await page.evaluate("""() => {
            const btns = [...document.querySelectorAll('button.challenge-button')];
            const b = btns.find(x => x.value === '5') || btns.find(x => x.textContent.includes('Residual Signal'));
            b && b.click();
        }""")
        for i in range(20):
            await asyncio.sleep(1)
            cls = await page.evaluate("document.querySelector('#challenge-window')?.className")
            if cls and 'show' in cls: break
            if i in (3,8): log("waiting modal", i, cls, "reqs5", [u for m,u in reqs if '/challenges/5' in u or 'view.js' in u][-3:])
        await asyncio.sleep(1)
        info = await page.evaluate("""() => {
            const w = document.querySelector('#challenge-window');
            const inp = w.querySelector('#challenge-input');
            return {
                placeholder: inp?.placeholder, value: inp?.value,
                inputOuter: inp?.outerHTML,
                submitRow: w.querySelector('.submit-row')?.outerHTML.slice(0,1500),
                sigs: [...w.querySelectorAll('.signal-audio')].map(b => b.outerHTML),
                desc: w.querySelector('.challenge-desc')?.innerHTML,
                scripts: [...document.querySelectorAll('script[src]')].map(s=>s.src),
                inlineScripts: [...document.querySelectorAll('script:not([src])')].map(s=>s.textContent.slice(0,300)),
                hasTaunt: document.documentElement.outerHTML.includes('too weak'),
            };
        }""")
        log("info", json.dumps(info, indent=1)[:4000])
        # response bodies
        for url, body in bodies:
            if '/challenges/5' in url or url.endswith('/challenges'):
                log("BODY", url, len(body))
                if 'too weak' in body:
                    i = body.find('too weak'); log("TAUNT in body:", body[max(0,i-300):i+200])
                else:
                    log("body head", body[:200])

        # Now test: what happens when we type into input / submit wrong flag? Check placeholder after.
        await page.fill("#challenge-input", "testflag")
        await page.evaluate("document.querySelector('#challenge-submit').click()")
        await asyncio.sleep(3)
        post = await page.evaluate("""() => {
            const w = document.querySelector('#challenge-window');
            const inp = w.querySelector('#challenge-input');
            return {placeholder: inp?.placeholder, value: inp?.value, html: w.querySelector('.notification-row')?.innerHTML.slice(0,2000)};
        }""")
        log("after submit", json.dumps(post)[:1500])
        await page.screenshot(path="/home/thinh/ctf/bypassctf/scratch/5/scrollprobe_taunt.png")
        await browser.close()

try:
    asyncio.run(main())
except Exception:
    import traceback; traceback.print_exc()
