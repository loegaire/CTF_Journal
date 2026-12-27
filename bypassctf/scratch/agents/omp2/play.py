import asyncio, json, sys
from playwright.async_api import async_playwright

async def main(path):
    cookies = json.load(open("dumps/session_cookies_auth.json"))
    extra = open("dumps/cookie_header_auth.txt").read().strip().split("; ")
    cl = [c for c in extra if c.startswith("cf_clearance=")]
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=False,
            args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx = await browser.new_context(viewport={"width":1365,"height":900}, locale="en-US",
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36")
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        # add session cookies from dump
        ck = []
        for c in cookies:
            if c.get("name") == "session":
                ck.append({"name": c["name"], "value": c["value"], "domain": c["domain"], "path": c.get("path","/"), "httpOnly": c.get("httpOnly", True)})
        if cl:
            ck.append({"name":"cf_clearance","value":cl[0].split("=",1)[1],"domain":".isdf.tech","path":"/"})
        await ctx.add_cookies(ck)
        page = await ctx.new_page()
        await page.goto("https://bypassctf.isdf.tech/challenges", wait_until="domcontentloaded", timeout=90000)
        await page.wait_for_timeout(4000)
        print("CHAL PAGE:", await page.title(), page.url[:100])
        resp = await page.goto(path, wait_until="domcontentloaded", timeout=90000)
        await page.wait_for_timeout(4000)
        print("STATUS:", resp.status if resp else None, "TITLE:", await page.title(), "URL:", page.url[:150])
        txt = await page.evaluate("document.body ? document.body.innerText : ''")
        print("TEXT:", txt[:3000])
        print("HTML head:", (await page.content())[:1500])
        await browser.close()

asyncio.run(main(sys.argv[1]))
