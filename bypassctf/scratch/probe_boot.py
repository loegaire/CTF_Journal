import asyncio, json
from playwright.async_api import async_playwright

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"

async def probe_boot(p, headless=True):
    """Playwright browser with CTFd cookies ONLY - never touches /play/sanity."""
    browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=headless,
        args=["--no-sandbox", "--disable-blink-features=AutomationControlled", "--ignore-certificate-errors"])
    ctx = await browser.new_context(viewport={"width": 1440, "height": 900}, locale="en-US",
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
    return browser, ctx, page

async def cf_wait(page, url, max_s=40):
    await page.goto(url, wait_until="domcontentloaded", timeout=90000)
    for i in range(max_s):
        t = await page.title()
        if "moment" not in t.lower():
            return True
        await asyncio.sleep(1.5)
    return False
