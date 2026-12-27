import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        pg.on('request', lambda r: print('REQ', r.method, r.url[:140]) if any(k in r.url for k in ['tineye','search']) else None)
        await pg.goto('https://tineye.com/',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(6)
        txt=await pg.inner_text('body'); print('URL0', pg.url[:150]); print('TEXT0', txt[:300].replace('\n',' | '))
        files=await pg.query_selector_all('input[type=file]')
        print('file inputs', len(files))
        if not files:
            await pg.screenshot(path='tineye0.png'); await br.close(); return
        await pg.screenshot(path='tineye_before.png')
        await files[0].set_input_files(IMG)
        await asyncio.sleep(15)
        print('URL1', pg.url[:250])
        txt=await pg.inner_text('body'); print('TEXTLEN', len(txt)); print(txt[:2000])
        await pg.screenshot(path='tineye_after.png')
        await br.close()
asyncio.run(main())
