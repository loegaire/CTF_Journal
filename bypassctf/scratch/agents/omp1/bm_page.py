import asyncio
from playwright.async_api import async_playwright
EXE="/home/thinh/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True, executable_path=EXE)
        ctx=await b.new_context(viewport={"width":1400,"height":900}, locale="en-US")
        page=await ctx.new_page()
        await page.goto("https://www.brooklynmuseum.org/objects/113653", wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(12000)
        print("TITLE:", await page.title())
        body=await page.inner_text("body")
        print(body[:3000].replace("\n"," | "))
        await page.screenshot(path="scratch/agents/omp1/bm_shot.png")
        await b.close()
asyncio.run(main())
