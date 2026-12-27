import asyncio, base64, urllib.parse
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
def decode_ck(h):
    q=urllib.parse.parse_qs(urllib.parse.urlparse(h).query)
    u=q.get('u',[''])[0]
    if u.startswith('a1'):
        s=u[2:]; s+='='*(-len(s)%4)
        try: return base64.urlsafe_b64decode(s).decode('utf-8','replace')
        except Exception: return None
    return None
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://www.bing.com/images',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(2)
        for sel in ['#bnp_btn_accept', 'button:has-text("Accept")']:
            try: await pg.click(sel, timeout=3000); break
            except Exception: pass
        await asyncio.sleep(1)
        try: await pg.click('#sb_sbi, [aria-label="Search using an image"]', timeout=8000)
        except Exception as e: print('click err', repr(e))
        await asyncio.sleep(2)
        files=await pg.query_selector_all('input[type=file]')
        await files[0].set_input_files(IMG)
        await asyncio.sleep(12)
        print('URL1', pg.url[:200])
        links=await pg.eval_on_selector_all('a', 'els=>els.map(e=>e.href)')
        for h in links:
            if '/ck/a' in h:
                d=decode_ck(h)
                if d and ('bcid' in d or 'sbi' in d or 'visual' in d.lower()):
                    print('DECODED:', d[:400])
        # now try a query + enter
        inp=pg.locator('textarea[name=q], input[name=q]').first
        try:
            await inp.click()
            await inp.fill('sculpture')
            await inp.press('Enter')
            await asyncio.sleep(10)
            print('URL2', pg.url[:250])
            txt=await pg.inner_text('body')
            print('TEXT2 len', len(txt)); print(txt[:1200])
            await pg.screenshot(path='bing_sbi5.png')
        except Exception as e: print('query err', repr(e))
        await br.close()
asyncio.run(main())
