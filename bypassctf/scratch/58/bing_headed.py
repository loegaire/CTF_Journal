import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        pg.on('request', lambda r: print('REQ', r.method, r.url[:160]) if any(k in r.url for k in ['upload','sbi','insight','visualsearch','images/search']) else None)
        await pg.goto('https://www.bing.com/images',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        for sel in ['#bnp_btn_accept','button:has-text("Accept")']:
            try: await pg.click(sel, timeout=2500); print('accepted'); break
            except Exception: pass
        await asyncio.sleep(1)
        try:
            await pg.click('#sb_sbi, [aria-label="Search using an image"], .camera', timeout=6000); print('camera clicked')
        except Exception as e: print('cam err', repr(e)[:120])
        await asyncio.sleep(2)
        files=await pg.query_selector_all('input[type=file]')
        print('file inputs', len(files))
        if not files: await br.close(); return
        await files[0].set_input_files(IMG)
        await asyncio.sleep(12)
        print('URL', pg.url[:250])
        txt=await pg.inner_text('body'); print('TEXTLEN', len(txt)); print(txt[:1500])
        await pg.screenshot(path='bing_headed.png')
        await br.close()
asyncio.run(main())
