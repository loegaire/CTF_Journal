import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        try:
            await pg.goto('https://www.bing.com/images',wait_until='domcontentloaded',timeout=60000)
            await asyncio.sleep(3)
            print('TITLE',await pg.title())
            # find camera search button
            html=await pg.content()
            open('bing_images.html','w').write(html)
            cands=await pg.query_selector_all('button, a, div[role=button], label')
            print('cands',len(cands))
            # find visible element mentioning camera / visual search
            found=False
            for el in cands:
                try:
                    txt=(await el.get_attribute('aria-label')) or (await el.get_attribute('title')) or ''
                    if 'camera' in txt.lower() or 'visual' in txt.lower() or 'image' in txt.lower():
                        print('EL',txt[:80])
                except Exception: pass
            # try direct upload input anywhere
            files=await pg.query_selector_all('input[type=file]')
            print('file inputs',len(files))
            if not files:
                # click camera button by aria-label
                btn=await pg.query_selector('[aria-label*="camera" i], [aria-label*="image" i][role=button], #sb_sbi')
                print('btn',btn)
                if btn:
                    await btn.click()
                    await asyncio.sleep(2)
                    files=await pg.query_selector_all('input[type=file]')
                    print('file inputs after click',len(files))
            if files:
                await files[0].set_input_files(IMG)
                print('uploaded')
                for _ in range(15):
                    await asyncio.sleep(3)
                    print('URL',pg.url[:160])
                    if 'images/search' in pg.url and 'sbi' in pg.url.lower() or 'view=detail' in pg.url:
                        break
                txt=await pg.inner_text('body')
                open('bing_sbi.txt','w').write(txt)
                print(txt[:2500])
            await pg.screenshot(path='bing_sbi.png', full_page=False)
        except Exception as e:
            print('ERR',repr(e))
        await br.close()
asyncio.run(main())
