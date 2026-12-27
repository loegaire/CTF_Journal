import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://www.bing.com/images',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(2)
        for sel in ['#bnp_btn_accept', 'button:has-text("Accept")']:
            try: await pg.click(sel, timeout=3000); break
            except Exception: pass
        await asyncio.sleep(1)
        try: await pg.click('#sb_sbi, [aria-label="Search using an image"]', timeout=8000)
        except Exception as e: print('click err', repr(e))
        await asyncio.sleep(2)
        files=await pg.query_selector_all('input[type=file]')
        await files[0].set_input_files(IMG)
        await asyncio.sleep(12)
        print('URL1', pg.url[:200])
        # click Images tab
        try:
            await pg.click('#b-scopeListItem-images a, a:has-text("Images")', timeout=5000)
        except Exception as e:
            print('images tab err', repr(e))
        await asyncio.sleep(10)
        print('URL2', pg.url[:400])
        # accept cookie banner if present
        try:
            await pg.click('#bnp_btn_accept', timeout=2000)
        except Exception: pass
        await asyncio.sleep(2)
        txt=await pg.inner_text('body')
        print('TEXT len', len(txt)); print(txt[:1500])
        await pg.screenshot(path='bing_sbi6.png')
        await br.close()
asyncio.run(main())
