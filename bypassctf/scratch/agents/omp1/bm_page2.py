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
        body=await page.inner_text("body")
        open("scratch/agents/omp1/bm_body.txt","w").write(body)
        import re
        for kw in ["photograph","Photograph","credit","Credit","Photo:","Digital","Download","rights","Rights","Brooklyn Museum photograph"]:
            for m in re.finditer(kw, body):
                s=max(0,m.start()-150); e=m.start()+200
                print(f"[{kw}] ...{body[s:e].replace(chr(10),' | ')}...")
                break
        await b.close()
asyncio.run(main())
