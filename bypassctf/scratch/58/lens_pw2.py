import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://lens.google.com/',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        files=await pg.query_selector_all('input[type=file]')
        await files[0].set_input_files(IMG)
        await asyncio.sleep(4)
        await pg.screenshot(path='lens_step1.png')
        btns=await pg.eval_on_selector_all('button, [role=button]', 'els=>els.map(e=>({t:e.innerText.slice(0,40), al:e.getAttribute("aria-label"), vs: getComputedStyle(e).visibility}))')
        print('BUTTONS', btns)
        # try clicking search/submit button
        for sel in ['button:has-text("Search")','button:has-text("Tìm kiếm")','button[aria-label*="Search"]','button[aria-label*="search"]','div[role=button]:has-text("Search")']:
            try:
                await pg.click(sel, timeout=3000); print('clicked', sel); await asyncio.sleep(8); break
            except Exception as e: pass
        print('URL1', pg.url[:300])
        await asyncio.sleep(5)
        print('URL2', pg.url[:300])
        txt=await pg.inner_text('body')
        open('lens_pw2.txt','w').write(txt); print('TEXTLEN', len(txt)); print(txt[:1500])
        await pg.screenshot(path='lens_pw2.png')
        await br.close()
asyncio.run(main())
