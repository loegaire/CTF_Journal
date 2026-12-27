import asyncio, sys, urllib.parse
from playwright.async_api import async_playwright

async def main(imgurl):
    url = "https://yandex.com/images/search?rpt=imageview&url=" + urllib.parse.quote(imgurl, safe='')
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx = await browser.new_context(viewport={"width":1400,"height":1000}, locale="en-US",
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36")
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page = await ctx.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=90000)
        await page.wait_for_timeout(9000)
        print("TITLE:", await page.title())
        print("URL:", page.url[:250])
        text = await page.evaluate("document.body ? document.body.innerText : ''")
        print("TEXT:", text[:5000])
        await browser.close()

asyncio.run(main(sys.argv[1]))
