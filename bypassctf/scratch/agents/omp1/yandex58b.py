import asyncio, json
from playwright.async_api import async_playwright
EXE="/home/thinh/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True, executable_path=EXE)
        ctx=await b.new_context(viewport={"width":1400,"height":900}, locale="en-US")
        page=await ctx.new_page()
        await page.goto("https://yandex.com/images/", wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(3000)
        inputs=await page.query_selector_all("input[type=file]")
        await inputs[0].set_input_files("artifacts/extracted/58/unknown_img.jpeg")
        await page.wait_for_timeout(12000)
        body=await page.inner_text("body")
        print(body[:4000])
        links=await page.evaluate("Array.from(document.querySelectorAll('a')).map(a=>a.href).filter(h=>h.includes('img_url')||h.includes('photo')||h.includes('objects'))")
        print("LINKS:", json.dumps(links[:20]))
        await b.close()
asyncio.run(main())
