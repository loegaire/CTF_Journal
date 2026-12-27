import asyncio, json, sys
from playwright.async_api import async_playwright

USER="hajjilla"
PASS="ctfpass"

async def handle_cf(page):
    for i in range(40):
        title = await page.title()
        if "Just a moment" not in title and "moment" not in title.lower():
            return True
        tries = [("iframe[src*='challenges.cloudflare.com']", 30),
                 ("iframe[title*='Cloudflare']", 30)]
        clicked=False
        for sel, dx in tries:
            try:
                el = await page.query_selector(sel)
                if el:
                    box = await el.bounding_box()
                    if box:
                        await page.mouse.move(box["x"]+box["width"]/2, box["y"]+box["height"]/2)
                        await page.mouse.click(box["x"]+dx, box["y"]+box["height"]/2)
                        clicked=True
                        break
            except Exception:
                pass
        await asyncio.sleep(1.5)
    return False

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            headless=False,
            args=["--no-sandbox","--disable-blink-features=AutomationControlled"]
        )
        ctx = await browser.new_context(
            viewport={"width":1400,"height":900},
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
        )
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        try:
            cookies=json.load(open("dumps/cf_cookies.json"))
            await ctx.add_cookies(cookies)
        except Exception as e:
            print("cookie load err", e)
        page = await ctx.new_page()
        await page.goto("https://bypassctf.isdf.tech/login", wait_until="domcontentloaded", timeout=60000)
        print("Loaded:", await page.title(), page.url)
        ok = await handle_cf(page)
        print("CF handled:", ok, await page.title(), page.url)
        # Wait for login form
        await page.wait_for_selector("#name", timeout=30000)
        await page.fill("#name", USER)
        await page.fill("#password", PASS)
        # solve turnstile if needed
        for attempt in range(20):
            tok = await page.eval_on_selector("input[name='cf-turnstile-response']", "el => el.value") if await page.query_selector("input[name='cf-turnstile-response']") else ""
            print("turnstile token len:", len(tok or ""))
            if tok:
                break
            # click widget iframe if present
            try:
                el = await page.query_selector(".cf-turnstile iframe") or await page.query_selector("iframe[src*='challenges.cloudflare.com']")
                if el:
                    box = await el.bounding_box()
                    if box:
                        print("click turnstile iframe at", box)
                        await page.mouse.click(box["x"]+30, box["y"]+box["height"]/2)
            except Exception as e:
                print("ts click err", e)
            await asyncio.sleep(1.5)
        print("Submitting...")
        await page.click("#_submit")
        for i in range(30):
            await asyncio.sleep(1)
            url=page.url
            if "/login" not in url:
                break
            # maybe CF or validation error
        print("After submit URL:", page.url, "Title:", await page.title())
        print("Body snippet:", (await page.inner_text("body"))[:500].replace("\n"," | "))
        cookies = await ctx.cookies()
        json.dump(cookies, open("dumps/session_cookies.json","w"), indent=2)
        for c in cookies:
            print("COOKIE", c["name"], c["domain"], c["value"][:60])
        # fetch API via page
        data = await page.evaluate("""async () => {
            const out = {};
            for (const ep of ['/api/v1/users/me','/api/v1/teams/me','/api/v1/challenges']) {
                const r = await fetch(ep, {headers:{'Accept':'application/json'}, cache:'no-store'});
                out[ep] = {status:r.status, body:(await r.text()).slice(0,20000)};
            }
            return out;
        }""")
        json.dump(data, open("dumps/login_api.json","w"), indent=2)
        for k,v in data.items():
            print(k, v["status"], v["body"][:300].replace("\n"," "))
        await asyncio.sleep(2)
        await browser.close()

asyncio.run(main())
