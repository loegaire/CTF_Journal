import asyncio, sys
from playwright.async_api import async_playwright

async def main(url):
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
            args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx = await browser.new_context(viewport={"width":1400,"height":1000},
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36",
            locale="en-US")
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page = await ctx.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=90000)
        await page.wait_for_timeout(8000)
        print("TITLE:", await page.title())
        print("URL:", page.url[:300])
        text = await page.evaluate("document.body ? document.body.innerText : ''")
        print("TEXT:", text[:5000])
        links = await page.evaluate("Array.from(document.querySelectorAll('a')).map(a => (a.innerText||'').trim()+' | '+a.href).filter(x=>x.length>5).slice(0,60)")
        print("LINKS:", "\n".join(links)[:4000])
        await page.screenshot(path="/tmp/lens_shot.png", full_page=False)
        await browser.close()

asyncio.run(main(open(sys.argv[1]).read().strip()))
