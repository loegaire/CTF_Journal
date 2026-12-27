import asyncio, json
from playwright.async_api import async_playwright

TOKEN="ctfd_323b3e656eef217b9832828f23fd8168007253aa7b751b45b1461b40444fdc3a"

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
        cookies=json.load(open("dumps/cf_cookies.json"))
        await ctx.add_cookies(cookies)
        page = await ctx.new_page()
        await page.goto("https://bypassctf.isdf.tech/challenges", wait_until="domcontentloaded", timeout=60000)
        print("Title1:", await page.title())
        for i in range(30):
            await asyncio.sleep(2)
            title = await page.title()
            print(i, "title:", title)
            if "Just a moment" not in title and "moment" not in title.lower():
                break
            try:
                iframe_el = await page.query_selector("iframe[src*='challenges.cloudflare.com']")
                if iframe_el:
                    box = await iframe_el.bounding_box()
                    if box:
                        await page.mouse.move(box["x"]+box["width"]/2, box["y"]+box["height"]/2)
                        await page.mouse.click(box["x"]+30, box["y"]+box["height"]/2)
                        print("clicked", box)
            except Exception as e:
                print("clickerr", e)
        print("Final title:", await page.title(), "URL:", page.url)
        # test fetch
        res = await page.evaluate("""async (token) => {
            const out = {};
            for (const [k, h] of Object.entries({
                tokjson: {Authorization: 'Token '+token, 'Content-Type':'application/json', 'Accept':'application/json'},
                bogusjson: {Authorization: 'Token bogus', 'Content-Type':'application/json', 'Accept':'application/json'},
                tokonly: {Authorization: 'Token '+token, 'Accept':'application/json'},
            })) {
                const r = await fetch('/api/v1/users/me', {headers:h, cache:'no-store'});
                out[k] = {status:r.status, body:(await r.text()).slice(0,300)};
            }
            return out;
        }""", TOKEN)
        print("FETCH:", json.dumps(res, indent=2))
        html = await page.content()
        open("dumps/challenge_page.html","w").write(html)
        print("HTML len", len(html), "title", await page.title())
        cookies = await ctx.cookies()
        json.dump(cookies, open("dumps/cf_cookies2.json","w"))
        await asyncio.sleep(2)
        await browser.close()

asyncio.run(main())
