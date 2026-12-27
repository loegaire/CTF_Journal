import asyncio, sys
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://lens.google.com/',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        print('URL0', pg.url[:200])
        try:
            await pg.click('button:has-text("Accept all"), button:has-text("I agree"), button:has-text("Accept")', timeout=3000)
            await asyncio.sleep(1)
        except Exception as e: print('consent', repr(e))
        files=await pg.query_selector_all('input[type=file]')
        print('file inputs', len(files))
        if not files:
            print((await pg.inner_text('body'))[:500]); await br.close(); return
        await files[0].set_input_files(IMG)
        for i in range(12):
            await asyncio.sleep(3)
            if i%3==2: print('URL', pg.url[:200])
        txt=await pg.inner_text('body')
        open('lens_pw.txt','w').write(txt)
        print('FINAL URL', pg.url[:250])
        print('TEXTLEN', len(txt))
        print(txt[:2000])
        await pg.screenshot(path='lens_pw.png')
        await br.close()
asyncio.run(main())
