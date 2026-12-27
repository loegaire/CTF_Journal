import asyncio, json, sys
from playwright.async_api import async_playwright

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"

async def fresh_context(p):
    browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
        args=["--no-sandbox", "--disable-blink-features=AutomationControlled",
              "--ignore-certificate-errors"])
    ctx = await browser.new_context(viewport={"width": 1366, "height": 900}, locale="en-US",
        user_agent=UA, ignore_https_errors=True)
    await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    ck = []
    for c in json.load(open("/home/thinh/ctf/bypassctf/dumps/session_cookies_auth.json")):
        if c.get("name") == "session":
            ck.append({"name": "session", "value": c["value"], "domain": c["domain"],
                       "path": c.get("path", "/"), "httpOnly": True})
    for c in open("/home/thinh/ctf/bypassctf/dumps/cookie_header_auth.txt").read().strip().split("; "):
        if c.startswith("cf_clearance="):
            ck.append({"name": "cf_clearance", "value": c.split("=", 1)[1], "domain": ".isdf.tech", "path": "/"})
    await ctx.add_cookies(ck)
    return browser, ctx

async def clear_cf(page, max_s=40):
    for i in range(max_s):
        t = await page.title()
        if "moment" not in t.lower():
            return True
        await asyncio.sleep(1.5)
    return False

async def open_app(ctx):
    page = await ctx.new_page()
    await page.goto("https://bypassctf.isdf.tech/play/sanity", wait_until="domcontentloaded", timeout=90000)
    ok = await clear_cf(page)
    print("cf cleared:", ok, "url:", page.url[:120])
    # the page auto-submits the ticket form to the app
    for i in range(20):
        await asyncio.sleep(1.5)
        if "16.178.198.97" in page.url:
            break
    print("url now:", page.url[:120])
    await page.wait_for_load_state("domcontentloaded")
    await asyncio.sleep(2)
    return page

async def dump(page):
    txt = await page.evaluate("document.body.innerText")
    print("TEXT>>>", txt[:2500])
    await page.screenshot(path="/home/thinh/ctf/bypassctf/scratch/sanity_screen.png")

async def main():
    async with async_playwright() as p:
        browser, ctx = await fresh_context(p)
        page = await open_app(ctx)
        await dump(page)
        # keep session cookies for reuse
        cookies = await ctx.cookies()
        json.dump(cookies, open("/home/thinh/ctf/bypassctf/scratch/sanity_pw_cookies.json", "w"))
        await browser.close()

asyncio.run(main())
