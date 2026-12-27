import asyncio, json, base64, os
from playwright.async_api import async_playwright

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
SP = "/home/thinh/ctf/bypassctf/scratch"
TEXT = "sanity-test-123"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled", "--ignore-certificate-errors"])
        ctx = await browser.new_context(viewport={"width": 1366, "height": 2200}, locale="en-US",
            user_agent=UA, ignore_https_errors=True)
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        ck = []
        for c in json.load(open("/home/thinh/ctf/bypassctf/dumps/session_cookies_auth.json")):
            if c.get("name") == "session":
                ck.append({"name": "session", "value": c["value"], "domain": c["domain"], "path": c.get("path", "/"), "httpOnly": True})
        for c in open("/home/thinh/ctf/bypassctf/dumps/cookie_header_auth.txt").read().strip().split("; "):
            if c.startswith("cf_clearance="):
                ck.append({"name": "cf_clearance", "value": c.split("=", 1)[1], "domain": ".isdf.tech", "path": "/"})
        await ctx.add_cookies(ck)
        page = await ctx.new_page()
        await page.goto("https://bypassctf.isdf.tech/play/sanity", wait_until="domcontentloaded", timeout=90000)
        for i in range(30):
            await asyncio.sleep(1.5)
            if "16.178.198.97" in page.url and "moment" not in (await page.title()).lower():
                break
        await page.wait_for_load_state("domcontentloaded")
        await asyncio.sleep(3)
        ta = page.locator("#entry")
        await ta.click()
        await ta.press("ControlOrMeta+a")
        await ta.press("Backspace")
        await asyncio.sleep(1)
        await asyncio.sleep(6)
        await asyncio.sleep(5)
        # save ALL imgs incl data URLs by decoding src directly
        imgs = await page.evaluate("""() => [...document.querySelectorAll('img')].map(i => ({src: i.src, cls: i.className, alt: i.alt}))""")
        os.makedirs(f"{SP}/s3rules", exist_ok=True)
        meta = []
        for i, im in enumerate(imgs):
            src = im["src"]
            if src.startswith("data:"):
                hdr, b64 = src.split(",", 1)
                ext = "png" if "png" in hdr else "jpg"
                fn = f"{SP}/s3rules/r{i:02d}_{im['cls'].replace(' ', '_')[:40]}.{ext}"
                open(fn, "wb").write(base64.b64decode(b64))
                meta.append({"i": i, "file": fn, "cls": im["cls"]})
            else:
                meta.append({"i": i, "file": None, "cls": im["cls"], "url": src[:120]})
        print(json.dumps(meta, indent=1))
        txt = await page.evaluate("document.body.innerText")
        print("PAGE TEXT:", txt[:800])
        val = await page.evaluate("document.querySelector('#entry')?.value")
        print("ENTRY VALUE:", repr(val))
        await page.screenshot(path=f"{SP}/sanity_rules.png", full_page=True)
        await browser.close()

asyncio.run(main())
