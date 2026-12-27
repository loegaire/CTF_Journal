import asyncio, json
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://lens.google.com/',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        files=await pg.query_selector_all('input[type=file]')
        await files[1].set_input_files(IMG)
        await asyncio.sleep(12)
        print('URL', pg.url[:400])
        open('lens_url.txt','w').write(pg.url)
        # dump tabs
        tabs=await pg.evaluate('''()=>[...document.querySelectorAll('[role=tab],a,button,div[jsaction]')].map(e=>{const r=e.getBoundingClientRect(); return {t:(e.innerText||'').trim().replace(/\\s+/g,' ').slice(0,50), tag:e.tagName, role:e.getAttribute('role')||'', x:r.x,y:r.y,w:r.width,h:r.height};}).filter(d=>d.w>0&&d.h>0&&d.t)''')
        seen=set()
        for d in tabs:
            if d['t'] in seen: continue
            seen.add(d['t'])
            if any(k in d['t'] for k in ['khớp','match','Tất cả','All','AI','Phản hồi']):
                print('TAB', d)
        # click exact matches tab
        for name in ['Kết quả khớp chính xác','Exact matches']:
            try:
                el=pg.get_by_text(name, exact=True).first
                await el.click(timeout=4000); print('clicked', name); break
            except Exception as e: print('click err', name, repr(e)[:100])
        await asyncio.sleep(6)
        print('URL2', pg.url[:400])
        txt=await pg.inner_text('body')
        open('lens_exact.txt','w').write(txt)
        print('TEXTLEN', len(txt))
        print(txt[:3000])
        links=await pg.evaluate('''()=>[...document.querySelectorAll('a')].map(e=>({h:e.href,t:(e.innerText||'').trim().replace(/\\s+/g,' ').slice(0,80)})).filter(d=>d.h&&d.t)''')
        open('lens_exact_links.json','w').write(json.dumps(links,indent=1))
        for d in links[:80]:
            print('LINK', d['t'], '|', d['h'][:160])
        await pg.screenshot(path='lens_exact.png')
        await br.close()
asyncio.run(main())
