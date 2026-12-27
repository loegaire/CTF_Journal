import asyncio
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        def on_req(r):
            u=r.url
            if any(k in u for k in ['upload','lens','search','visual']):
                print('REQ', r.method, u[:180])
        def on_resp(r):
            u=r.url
            if any(k in u for k in ['upload','lens','searchbyimage','v3/upload','google.com/search']):
                print('RESP', r.status, u[:180])
        pg.on('request', on_req); pg.on('response', on_resp)
        pg.on('console', lambda m: print('CONSOLE', m.type, m.text[:200]) if m.type in ('error','warning') else None)
        await pg.goto('https://lens.google.com/',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        files=await pg.query_selector_all('input[type=file]')
        for i,f in enumerate(files):
            print('INPUT', i, await f.evaluate('e=>e.outerHTML.slice(0,300)'))
        await files[0].set_input_files(IMG)
        # poll for search button visible
        for k in range(20):
            await asyncio.sleep(1)
            info=await pg.evaluate('''() => {
              const els=[...document.querySelectorAll('button,[role=button],div[jsaction]')];
              const out=[];
              for(const e of els){const s=(e.innerText||'').trim(); const a=e.getAttribute('aria-label')||''; const r=e.getBoundingClientRect();
                if((s==='Tìm kiếm'||s==='Search'||a.includes('Tìm trên Google')||a.includes('Search'))&&r.width>0&&r.height>0){out.push({tag:e.tagName,s:s,a:a,x:r.x,y:r.y,w:r.width,h:r.height,cls:(e.className||'').toString().slice(0,60)});}}
              return out;}''')
            if info:
                print('VISIBLE BUTTONS', info); break
        await pg.screenshot(path='lens_pw4_before.png')
        # click the smallest visible one
        if info:
            info.sort(key=lambda d:d['w']*d['h'])
            b=info[0]
            await pg.mouse.click(b['x']+b['w']/2, b['y']+b['h']/2)
            print('clicked at', b['x']+b['w']/2, b['y']+b['h']/2)
        for i in range(12):
            await asyncio.sleep(2)
            if i%3==2: print('URL', pg.url[:200])
        txt=await pg.inner_text('body')
        print('TEXTLEN', len(txt)); print(txt[:1200])
        await pg.screenshot(path='lens_pw4_after.png')
        await br.close()
asyncio.run(main())
