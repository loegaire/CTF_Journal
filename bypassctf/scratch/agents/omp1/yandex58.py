import asyncio
from playwright.async_api import async_playwright
EXE="/home/thinh/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True, executable_path=EXE)
        ctx=await b.new_context(viewport={"width":1400,"height":900}, locale="en-US")
        page=await ctx.new_page()
        await page.goto("https://yandex.com/images/", wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(4000)
        print("TITLE:", await page.title(), "URL:", page.url)
        inputs=await page.query_selector_all("input[type=file]")
        print("file inputs:", len(inputs))
        if not inputs:
            # click camera icon: look for buttons
            btns=await page.query_selector_all("button, [role=button]")
            print("buttons:", len(btns))
            for i,bt in enumerate(btns[:20]):
                t=(await bt.inner_text() or "")[:40]
                print(i, t.replace("\n"," "))
        else:
            await inputs[0].set_input_files("artifacts/extracted/58/unknown_img.jpeg")
            await page.wait_for_timeout(10000)
            print("AFTER URL:", page.url)
            body=await page.inner_text("body")
            print("BODY:", body[:2500].replace("\n"," | "))
            await page.screenshot(path="scratch/agents/omp1/yandex_shot.png")
        await b.close()
asyncio.run(main())
