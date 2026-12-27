import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://lens.google.com/',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        files=await pg.query_selector_all('input[type=file]')
        await files[0].set_input_files(IMG)
        await asyncio.sleep(5)
        # click element containing exact text 'Tìm kiếm' or 'Search'
        res=await pg.evaluate('''() => {
          const els=[...document.querySelectorAll('button,[role=button],span,div')];
          const t=els.filter(e=>{const s=(e.innerText||'').trim(); const r=e.getBoundingClientRect(); return (s==='Tìm kiếm'||s==='Search') && r.width>0 && r.height>0;});
          if(!t.length) return 'none';
          // prefer innermost
          t.sort((a,b)=>a.getBoundingClientRect().width-b.getBoundingClientRect().width);
          const el=t[0]; el.click(); return 'clicked '+el.tagName+' '+el.getBoundingClientRect().width;
        }''')
        print('JS', res)
        for i in range(10):
            await asyncio.sleep(3)
            if i%2==1: print('URL', pg.url[:200])
        txt=await pg.inner_text('body')
        open('lens_pw3.txt','w').write(txt)
        print('TEXTLEN', len(txt)); print(txt[:2500])
        await pg.screenshot(path='lens_pw3.png')
        await br.close()
asyncio.run(main())
