import asyncio, json, sys
from playwright.async_api import async_playwright

async def clear_cf(page, max_s=40):
    for i in range(max_s):
        t = await page.title()
        if "Just a moment" not in t and "moment" not in t.lower():
            return True
        try:
            el = await page.query_selector("input[name='cf-turnstile-response']") or await page.query_selector("iframe[src*='challenges.cloudflare.com']")
            if el:
                box = await el.bounding_box()
                if box: await page.mouse.click(box["x"]+box["width"]/2, box["y"]+box["height"]/2)
        except Exception: pass
        await asyncio.sleep(1.5)
    return False

async def main(paths):
    ck = []
    for c in json.load(open("dumps/session_cookies_auth.json")):
        if c.get("name") == "session":
            ck.append({"name": c["name"], "value": c["value"], "domain": c["domain"], "path": c.get("path", "/"), "httpOnly": c.get("httpOnly", True)})
    for c in open("dumps/cookie_header_auth.txt").read().strip().split("; "):
        if c.startswith("cf_clearance="):
            ck.append({"name": "cf_clearance", "value": c.split("=",1)[1], "domain": ".isdf.tech", "path": "/"})
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=False, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx = await browser.new_context(viewport={"width":1365,"height":900}, locale="en-US",
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36")
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        await ctx.add_cookies(ck)
        page = await ctx.new_page()
        await page.goto("https://bypassctf.isdf.tech/challenges", wait_until="domcontentloaded", timeout=90000)
        await clear_cf(page); await page.wait_for_load_state("domcontentloaded"); await asyncio.sleep(3)
        for path in paths:
            r = await page.evaluate("""async (p) => {
                try {
                  const res = await fetch(p, {redirect:'follow', cache:'no-store'});
                  const t = await res.text();
                  const doc = new DOMParser().parseFromString(t, 'text/html');
                  return {status: res.status, url: res.url, text: (doc.body ? doc.body.innerText : '').slice(0, 3000)};
                } catch (e) { return {error: String(e)}; }
            }""", path)
            print("="*20, path); print(json.dumps(r)[:3500])
        await browser.close()

asyncio.run(main(sys.argv[1:]))
