import asyncio, json
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        async def on_resp(r):
            u=r.url
            if 'kblob' in u or '/images/sbi' in u:
                try:
                    b=await r.text()
                    print('RESP', r.status, u[:120], 'len', len(b))
                    print('  BODY', b[:1200].replace('\n',' '))
                    open('bing_sbi_resp_'+('kblob' if 'kblob' in u else 'sbi')+'.txt','w').write(b)
                except Exception as e: print('resp err', e)
        pg.on('response', lambda r: asyncio.ensure_future(on_resp(r)))
        await pg.goto('https://www.bing.com/images',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        for sel in ['#bnp_btn_accept','button:has-text("Accept")']:
            try: await pg.click(sel, timeout=2500); print('accepted'); break
            except Exception: pass
        await asyncio.sleep(1)
        try: await pg.click('#sb_sbi, [aria-label="Search using an image"], .camera', timeout=6000)
        except Exception as e: print('cam err', repr(e)[:120])
        await asyncio.sleep(2)
        files=await pg.query_selector_all('input[type=file]')
        await files[0].set_input_files(IMG)
        await asyncio.sleep(12)
        print('URL', pg.url[:250])
        # decode Links tab urls
        links=await pg.eval_on_selector_all('a', 'els=>els.map(e=>e.href)')
        import base64, urllib.parse
        for h in links:
            if '/ck/a' in h:
                q=urllib.parse.parse_qs(urllib.parse.urlparse(h).query)
                u=q.get('u',[''])[0]
                if u.startswith('a1'):
                    s=u[2:]+'='*(-len(u[2:])%4)
                    try:
                        d=base64.urlsafe_b64decode(s).decode('utf-8','replace')
                        if d.startswith('/images/search') or 'bcid' in d:
                            print('IMAGESLINK', d[:250])
                    except Exception: pass
        await br.close()
asyncio.run(main())
