import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        try:
            await pg.goto('https://tineye.com/',wait_until='domcontentloaded',timeout=60000)
            await asyncio.sleep(4)
            print('TITLE',await pg.title())
            files=await pg.query_selector_all('input[type=file]')
            print('file inputs',len(files))
            if files:
                await files[0].set_input_files(IMG)
                await asyncio.sleep(2)
                # press enter or click submit
                try:
                    await pg.keyboard.press('Enter')
                except Exception: pass
                for _ in range(20):
                    await asyncio.sleep(3)
                    print('URL',pg.url[:150])
                    txt=await pg.inner_text('body')
                    if 'match' in txt.lower() or 'results' in pg.url.lower():
                        break
                txt=await pg.inner_text('body')
                open('tineye_result.txt','w').write(txt)
                print(txt[:3000])
            await pg.screenshot(path='tineye.png', full_page=False)
        except Exception as e:
            print('ERR',repr(e))
        await br.close()
asyncio.run(main())
