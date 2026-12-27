import asyncio, json, sys, re
from playwright.async_api import async_playwright

async def clear_cf(page, max_s=40):
    for i in range(max_s):
        t = await page.title()
        if "Just a moment" not in t and "moment" not in t.lower() and "Attention Required" not in t:
            return True
        try:
            el = await page.query_selector("input[name='cf-turnstile-response']") or await page.query_selector("iframe[src*='challenges.cloudflare.com']")
            if el:
                box = await el.bounding_box()
                if box:
                    await page.mouse.click(box["x"] + box["width"]/2, box["y"] + box["height"]/2)
        except Exception:
            pass
        await asyncio.sleep(1.5)
    return False

async def main(js_url_list):
    ck = []
    for c in json.load(open("dumps/session_cookies_auth.json")):
        if c.get("name") == "session":
            ck.append({"name": c["name"], "value": c["value"], "domain": c["domain"], "path": c.get("path", "/"), "httpOnly": c.get("httpOnly", True)})
    extra = open("dumps/cookie_header_auth.txt").read().strip().split("; ")
    for c in extra:
        if c.startswith("cf_clearance="):
            ck.append({"name": "cf_clearance", "value": c.split("=",1)[1], "domain": ".isdf.tech", "path": "/"})
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=False,
            args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx = await browser.new_context(viewport={"width":1365,"height":900}, locale="en-US",
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36")
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        await ctx.add_cookies(ck)
        page = await ctx.new_page()
        await page.goto("https://bypassctf.isdf.tech/challenges", wait_until="domcontentloaded", timeout=90000)
        ok = await clear_cf(page)
        print("CF cleared:", ok, "title:", await page.title())
        try:
            await page.wait_for_load_state("domcontentloaded", timeout=20000)
        except Exception: pass
        await asyncio.sleep(3)
        print("after wait:", await page.title(), page.url[:80])
        for path in js_url_list:
            r = await page.evaluate("""async (p) => {
                try {
                  const res = await fetch(p, {headers: {'Accept':'text/html,application/xhtml+xml,application/json'}, redirect: 'follow', cache: 'no-store'});
                  const t = await res.text();
                  return {status: res.status, url: res.url, len: t.length, text: t.slice(0, 4000)};
                } catch (e) { return {error: String(e)}; }
            }""", path)
            print("="*20, path)
            print(json.dumps(r)[:4000])
        await browser.close()

asyncio.run(main(sys.argv[1:]))
