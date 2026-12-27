import asyncio, json
from playwright.async_api import async_playwright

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
        print("Final title:", await page.title())
        print("URL:", page.url)
        cookies = await ctx.cookies()
        for c in cookies:
            print("COOKIE", c["name"], c["value"], c["domain"])
        html = await page.content()
        print("HTML len", len(html))
        print(html[:500])
        with open("dumps/cf_cookies.json","w") as f:
            json.dump(cookies,f)
        with open("dumps/cf_page.html","w") as f:
            f.write(html)
        await asyncio.sleep(3)
        await browser.close()

asyncio.run(main())
