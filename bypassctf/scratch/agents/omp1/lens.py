import asyncio, json
from playwright.async_api import async_playwright
EXE="/home/thinh/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True, executable_path=EXE)
        ctx=await b.new_context(viewport={"width":1400,"height":900}, locale="en-US")
        page=await ctx.new_page()
        await page.goto("https://lens.google.com/", wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(3000)
        print("TITLE:", await page.title())
        print("URL:", page.url)
        inputs=await page.query_selector_all("input[type=file]")
        print("file inputs:", len(inputs))
        if inputs:
            await inputs[0].set_input_files("artifacts/extracted/58/unknown_img.jpeg")
            await page.wait_for_timeout(8000)
            print("AFTER UPLOAD URL:", page.url)
            body=await page.inner_text("body")
            print("BODY:", body[:3000].replace("\n"," | "))
            await page.screenshot(path="scratch/agents/omp1/lens_shot.png")
        await b.close()
asyncio.run(main())
