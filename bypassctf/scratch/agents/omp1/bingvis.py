import asyncio
from playwright.async_api import async_playwright
EXE="/home/thinh/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True, executable_path=EXE)
        ctx=await b.new_context(viewport={"width":1400,"height":900}, locale="en-US")
        page=await ctx.new_page()
        await page.goto("https://www.bing.com/visualsearch", wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(4000)
        print("TITLE:", await page.title(), "URL:", page.url)
        inputs=await page.query_selector_all("input[type=file]")
        print("file inputs:", len(inputs))
        if inputs:
            await inputs[0].set_input_files("artifacts/extracted/58/unknown_img.jpeg")
            await page.wait_for_timeout(15000)
            print("AFTER:", page.url)
            body=await page.inner_text("body")
            print(body[:3000].replace("\n"," | "))
            await page.screenshot(path="scratch/agents/omp1/bingvis_shot.png")
        await b.close()
asyncio.run(main())
