import asyncio, sys
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch')
from sanity_step import boot, state
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser, ctx, page = await boot(p)
        for k in range(10):
            st = await state(page)
            print("TEXT:", st["text"][:300], flush=True)
            if "Reveal flag" in st["text"]:
                # click reveal flag
                btns = page.locator("button:has-text('Reveal flag')")
                if await btns.count():
                    await btns.first.click()
                    await asyncio.sleep(2)
                    body = await page.evaluate("document.body.innerText")
                    print("AFTER CLICK:", body[:800])
                    await page.screenshot(path="/home/thinh/ctf/bypassctf/scratch/s3reveal.png", full_page=True)
                    open("/home/thinh/ctf/bypassctf/scratch/s3flag.txt", "w").write(body)
                break
            if "Sanity check passed" in st["text"] or "Slow as a Sloth" in st["text"]:
                break
            await asyncio.sleep(2)
        await browser.close()

asyncio.run(main())
