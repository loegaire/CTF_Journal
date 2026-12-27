import asyncio
from playwright.async_api import async_playwright

URL = "https://www.instagram.com/bypass_ctf/"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"])
        ctx = await browser.new_context(viewport={"width": 1440, "height": 900},
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36")
        page = await ctx.new_page()
        await page.goto(URL, wait_until="domcontentloaded", timeout=90000)
        await asyncio.sleep(5)
        print("title:", await page.title())
        html = await page.content()
        open("/home/thinh/ctf/bypassctf/scratch/ig_profile.html", "w").write(html)
        print("html len:", len(html))
        # look for flag-ish strings
        import re
        hits = re.findall(r"BYPASS[_A-Za-z0-9{}!@#$%^&*=+-]{4,}", html)
        print("flagish:", sorted(set(hits))[:20])
        # extract captions
        captions = await page.evaluate("[...document.querySelectorAll('img[alt]')].map(e => e.alt).filter(a => a.length > 20)")
        print("captions sample:", len(captions), captions[:10])
        # check meta description / og
        meta = await page.evaluate("document.querySelector('meta[property=\"og:description\"]')?.content || document.querySelector('meta[name=description]')?.content")
        print("meta:", meta)
        await browser.close()

asyncio.run(main())
