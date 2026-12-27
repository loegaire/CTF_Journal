import asyncio, json
from playwright.async_api import async_playwright

CREDS=[("hajjilla","ctfpass"),("hajjilla","ctfpass "),(" hajjilla","ctfpass")]

async def handle_cf(page):
    for i in range(40):
        title = await page.title()
        if "Just a moment" not in title and "moment" not in title.lower():
            return True
        try:
            el = await page.query_selector("iframe[src*='challenges.cloudflare.com']")
            if el:
                box = await el.bounding_box()
                if box:
                    await page.mouse.click(box["x"]+30, box["y"]+box["height"]/2)
        except Exception:
            pass
        await asyncio.sleep(1.5)
    return False

async def solve_turnstile(page):
    for i in range(30):
        try:
            el = await page.query_selector("input[name='cf-turnstile-response']")
            if el:
                v = await el.input_value()
                if v and len(v)>50:
                    print("turnstile solved len", len(v))
                    return True
        except Exception:
            pass
        try:
            el = await page.query_selector(".cf-turnstile iframe") or await page.query_selector("iframe[src*='challenges.cloudflare.com']")
            if el:
                box = await el.bounding_box()
                if box:
                    await page.mouse.click(box["x"]+30, box["y"]+box["height"]/2)
        except Exception:
            pass
        await asyncio.sleep(1.5)
    return False

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=False,
            args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx = await browser.new_context(viewport={"width":1400,"height":900},
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36")
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page = await ctx.new_page()
        for user, pw in CREDS:
            await page.goto("https://bypassctf.isdf.tech/login", wait_until="domcontentloaded", timeout=60000)
            await handle_cf(page)
            await page.wait_for_selector("#name", timeout=30000)
            await page.fill("#name", "")
            await page.fill("#password", "")
            await page.fill("#name", user)
            await page.fill("#password", pw)
            await solve_turnstile(page)
            nv = await page.eval_on_selector("#name", "e=>e.value")
            pv = await page.eval_on_selector("#password", "e=>e.value")
            nonce = await page.eval_on_selector("#nonce", "e=>e.value")
            ts = await page.eval_on_selector("input[name='cf-turnstile-response']", "e=>e.value")
            print(f"TRY user={user!r} pw={pw!r} fieldvals=({nv!r},{pv!r}) nonce={nonce[:12]} tslen={len(ts)}")
            await page.click("#_submit")
            await asyncio.sleep(4)
            print(" after:", page.url, await page.title())
            txt = await page.inner_text("body")
            for line in txt.splitlines():
                if "incorrect" in line.lower() or "welcome" in line.lower() or "challenge" in line.lower():
                    print("  msg:", line.strip())
            if "/login" not in page.url:
                print("LOGIN SUCCESS with", user, pw)
                json.dump(await ctx.cookies(), open("dumps/session_cookies_auth.json","w"), indent=2)
                # fetch API
                data = await page.evaluate("""async () => {
                    const out = {};
                    for (const ep of ['/api/v1/users/me','/api/v1/teams/me','/api/v1/challenges']) {
                        const r = await fetch(ep, {headers:{'Accept':'application/json'}, cache:'no-store'});
                        out[ep] = {status:r.status, body:(await r.text()).slice(0,100000)};
                    }
                    return out;
                }""")
                json.dump(data, open("dumps/login_api.json","w"), indent=2)
                for k,v in data.items(): print(k, v["status"], v["body"][:200].replace("\n"," "))
                break
        await asyncio.sleep(1)
        await browser.close()

asyncio.run(main())
