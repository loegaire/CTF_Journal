import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://tineye.com/',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(5)
        # try clicking the turnstile checkbox via frame locator
        for attempt in range(3):
            try:
                fr=pg.frame_locator('iframe[src*="challenges.cloudflare.com"]')
                cb=fr.locator('input[type=checkbox]')
                await cb.click(timeout=5000)
                print('clicked checkbox via frame locator')
                break
            except Exception as e:
                print('checkbox err', repr(e)[:120])
                # fallback: mouse click at screenshot coords
                try:
                    await pg.mouse.click(352,444); print('mouse click 352,444'); break
                except Exception as e2: print('mouse err', repr(e2)[:80])
            await asyncio.sleep(3)
        files=[]
        for i in range(12):
            await asyncio.sleep(3)
            files=await pg.query_selector_all('input[type=file]')
            if files: print('ready at', i*3,'s'); break
        print('URL0', pg.url[:200], 'inputs', len(files))
        if not files:
            await pg.screenshot(path='tineye_stuck2.png'); await br.close(); return
        await files[0].set_input_files(IMG)
        for i in range(8):
            await asyncio.sleep(3)
            print('URL', pg.url[:200])
            if 'search' in pg.url: break
        txt=await pg.inner_text('body'); print('TEXTLEN', len(txt)); print(txt[:3000])
        await pg.screenshot(path='tineye_result.png')
        await br.close()
asyncio.run(main())
