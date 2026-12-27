import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        pg.on('request', lambda r: print('REQ', r.method, r.url[:160]) if any(k in r.url for k in ['lens','search','upload']) else None)
        await pg.goto('https://lens.google.com/',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        files=await pg.query_selector_all('input[type=file]')
        await files[0].set_input_files(IMG)
        await asyncio.sleep(8)
        # find aria-label search-by-image element
        info=await pg.evaluate('''() => {
          const els=[...document.querySelectorAll('[aria-label]')];
          return els.map(e=>{const r=e.getBoundingClientRect(); return {al:e.getAttribute('aria-label'), tag:e.tagName, x:r.x,y:r.y,w:r.width,h:r.height};}).filter(d=>d.w>0&&d.h>0&&((d.al||'').toLowerCase().includes('search by image')||(d.al||'').includes('hình ảnh')||(d.al||'').toLowerCase().includes('lens')));}''')
        print('LENS BTNS', info)
        if info:
            # click each candidate in turn? first click the one named 'Tìm kiếm bằng hình ảnh'
            cand=[d for d in info if 'hình ảnh' in (d['al'] or '')] or info
            b=cand[0]
            await pg.mouse.click(b['x']+b['w']/2, b['y']+b['h']/2)
            print('clicked', b['al'])
        await asyncio.sleep(5)
        print('URL1', pg.url[:250])
        await asyncio.sleep(8)
        print('URL2', pg.url[:250])
        txt=await pg.inner_text('body'); print('TEXTLEN', len(txt)); print(txt[:1500])
        await pg.screenshot(path='lens_pw6.png')
        await br.close()
asyncio.run(main())
