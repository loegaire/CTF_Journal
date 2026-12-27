import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://www.bing.com/images',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        # click the "Search using an image" control
        try:
            await pg.click('#sb_sbi, [aria-label="Search using an image"], [title="Search using an image"]', timeout=8000)
        except Exception as e:
            print('click err', repr(e))
        await asyncio.sleep(2)
        files=await pg.query_selector_all('input[type=file]')
        print('file inputs', len(files))
        if not files:
            print(await pg.inner_text('body')[:500]); await br.close(); return
        await files[0].set_input_files(IMG)
        print('set files')
        for i in range(20):
            await asyncio.sleep(3)
            print('URL', pg.url[:180])
            txt=await pg.inner_text('body')
            if 'Pages with' in txt or 'Visual Search' in txt and 'results' in txt.lower():
                break
        txt=await pg.inner_text('body')
        open('bing_sbi2.txt','w').write(txt)
        print('TEXTLEN', len(txt))
        print(txt[:3000])
        await pg.screenshot(path='bing_sbi2.png')
        await br.close()
asyncio.run(main())
