import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        async def on_resp(r):
            u=r.url
            if 'crupload' in u:
                try:
                    b=await r.text()
                    print('CRUPLOAD BODY', b[:3000])
                except Exception as e: print('bodyerr', e)
        pg.on('response', lambda r: asyncio.ensure_future(on_resp(r)))
        await pg.goto('https://lens.google.com/',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        files=await pg.query_selector_all('input[type=file]')
        await files[0].set_input_files(IMG)
        await asyncio.sleep(10)
        print('URL', pg.url[:300])
        await pg.screenshot(path='lens_pw5.png')
        await br.close()
asyncio.run(main())
