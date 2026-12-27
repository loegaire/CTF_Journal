import asyncio, json, base64, os
from playwright.async_api import async_playwright

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
SP = "/home/thinh/ctf/bypassctf/scratch"

async def boot(p):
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
    return browser, ctx, page

async def save_rules(page, tag):
    imgs = await page.evaluate("""() => [...document.querySelectorAll('img')].map(i => ({src: i.src, cls: i.className}))""")
    os.makedirs(f"{SP}/s3rules", exist_ok=True)
    meta = []
    for i, im in enumerate(imgs):
        src = im["src"]
        if src.startswith("data:"):
            hdr, b64 = src.split(",", 1)
            fn = f"{SP}/s3rules/{tag}_{i:02d}_{im['cls'].replace(' ', '_')[:36]}.png"
            open(fn, "wb").write(base64.b64decode(b64))
            meta.append({"file": fn, "cls": im["cls"]})
    return meta

async def state(page):
    return await page.evaluate("""() => ({
      text: document.body.innerText,
      value: document.querySelector('#entry')?.value,
      rules: [...document.querySelectorAll('.rule-card')].map(c => ({
        id: c.querySelector('.rule-number')?.innerText,
        text: c.innerText.replace(/\\n+/g, ' | '),
        passed: c.className.includes('passed'),
        imgs: [...c.querySelectorAll('img')].map(i => ({src: i.src.slice(0, 60), cls: i.className}))
      })),
      buttons: [...document.querySelectorAll('button')].map(b => ({t:(b.innerText||'').trim().slice(0,40), cls:b.className, disabled:b.disabled})),
      inputs: [...document.querySelectorAll('input,textarea')].map(i => ({id: i.id, cls: i.className, value: (i.value||'').slice(0,60)}))
    })""")

async def main():
    async with async_playwright() as p:
        browser, ctx, page = await boot(p)
        ta = page.locator("#entry")
        await ta.click()
        val = await page.evaluate("document.querySelector('#entry')?.value")
        print("CURRENT VALUE:", repr(val))
        # re-send the current text to trigger evaluate: retype it
        await ta.press("ControlOrMeta+a")
        await ta.press("Backspace")
        await asyncio.sleep(0.6)
        await ta.type(val or "sanity-test", delay=45)
        await asyncio.sleep(5)
        st = await state(page)
        print(json.dumps(st, indent=1)[:4000])
        meta = await save_rules(page, "probe")
        print("SAVED:", json.dumps(meta, indent=1))
        await page.screenshot(path=f"{SP}/sanity_probe.png", full_page=True)
        await browser.close()

asyncio.run(main())
