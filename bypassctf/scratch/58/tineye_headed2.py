import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://tineye.com/',wait_until='domcontentloaded',timeout=60000)
        files=[]
        for i in range(15):
            await asyncio.sleep(3)
            files=await pg.query_selector_all('input[type=file]')
            t=await pg.inner_text('body')
            if files or 'search' in t.lower() and len(t)>500:
                print('ready at', i*3,'s; inputs',len(files),'textlen',len(t)); break
        print('URL0', pg.url[:200])
        if not files:
            print((await pg.inner_text('body'))[:400]); await pg.screenshot(path='tineye_stuck.png'); await br.close(); return
        await files[0].set_input_files(IMG)
        await asyncio.sleep(12)
        print('URL1', pg.url[:250])
        txt=await pg.inner_text('body'); print('TEXTLEN', len(txt)); print(txt[:2500])
        await pg.screenshot(path='tineye_result.png')
        await br.close()
asyncio.run(main())
