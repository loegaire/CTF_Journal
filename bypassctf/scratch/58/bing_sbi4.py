import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://www.bing.com/images',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(2)
        for sel in ['#bnp_btn_accept', 'button:has-text("Accept")']:
            try:
                await pg.click(sel, timeout=3000); break
            except Exception: pass
        await asyncio.sleep(1)
        try: await pg.click('#sb_sbi, [aria-label="Search using an image"]', timeout=8000)
        except Exception as e: print('click err', repr(e))
        await asyncio.sleep(2)
        files=await pg.query_selector_all('input[type=file]')
        await files[0].set_input_files(IMG)
        await asyncio.sleep(12)
        print('URL1', pg.url[:250])
        # dump interesting links/attrs
        links=await pg.eval_on_selector_all('a', 'els=>els.map(e=>[e.href,e.innerText.slice(0,40)])')
        for h,t in links:
            if any(k in h for k in ['sbi','bcid','visual','insight','images/search']):
                print('LINK', h[:300], '|', t.replace('\n',' '))
        # print tab urls
        tabs=await pg.eval_on_selector_all('.b_tptn, li a, [role=tab]', 'els=>els.map(e=>[e.href||e.getAttribute("data-url")||"", e.innerText.slice(0,30)])')
        for h,t in tabs:
            print('TAB', str(h)[:200], '|', t.replace('\n',' '))
        # click Images tab inside b_scopeBar / nav
        try:
            await pg.click('a:has-text("Images")', timeout=5000)
            await asyncio.sleep(8)
            print('URL2', pg.url[:250])
            txt=await pg.inner_text('body')
            print('TEXTLEN2', len(txt)); print(txt[:800])
            await pg.screenshot(path='bing_sbi4_imgtab.png')
        except Exception as e: print('imgtab err', repr(e))
        await pg.screenshot(path='bing_sbi4.png')
        await br.close()
asyncio.run(main())
