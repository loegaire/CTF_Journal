import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        pg.on('request', lambda r: print('REQ', r.method, r.url[:200]) if any(k in r.url for k in ['lens','upload','search']) else None)
        pg.on('response', lambda r: print('RESP', r.status, r.url[:200]) if any(k in r.url for k in ['lens','upload','search']) else None)
        await pg.goto('https://lens.google.com/',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        files=await pg.query_selector_all('input[type=file]')
        print('n inputs', len(files))
        await files[1].set_input_files(IMG)
        for i in range(15):
            await asyncio.sleep(3)
            if i%3==2: print('URL', pg.url[:250])
        txt=await pg.inner_text('body'); print('TEXTLEN', len(txt)); print(txt[:2000])
        await pg.screenshot(path='lens_pw8.png')
        await br.close()
asyncio.run(main())
