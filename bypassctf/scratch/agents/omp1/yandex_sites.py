import asyncio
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
        # click Sites tab
        try:
            await page.click("text=Sites", timeout=8000)
            await page.wait_for_timeout(6000)
        except Exception as e:
            print("sites click fail", e)
            # navigate via URL
            cbir=page.url.split("cbir_id=")[1].split("&")[0] if "cbir_id=" in page.url else None
            print("cbir:", cbir, "url:", page.url[:200])
        body=await page.inner_text("body")
        print(body[:5000].replace("\n"," | "))
        await b.close()
asyncio.run(main())
