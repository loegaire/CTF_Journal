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
        await asyncio.sleep(8)
        # list visible clickable texts
        vis=await pg.evaluate('''() => {
          const els=[...document.querySelectorAll('a,button,[role=button],[role=link],div[jsaction]')];
          const out=[];
          for(const e of els){const r=e.getBoundingClientRect(); const s=(e.innerText||'').trim().replace(/\\s+/g,' ').slice(0,60);
            if(r.width>0&&r.height>0&&s) out.push({s, tag:e.tagName, href:e.href||'', x:r.x,y:r.y,w:r.width,h:r.height});}
          const seen=new Set(); return out.filter(d=>{const k=d.s+d.x+d.y; if(seen.has(k)) return false; seen.add(k); return true;});}''')
        for d in vis: print('VIS', d['tag'], d['s'][:50], d['x'], d['y'], d['w'], d['h'], d['href'][:80])
        # click 'Xem trang đầu tiên tìm được' if present
        target=None
        for d in vis:
            if 'trang đầu tiên' in d['s'] or 'first page' in d['s'].lower(): target=d; break
        if target:
            await pg.mouse.click(target['x']+target['w']/2, target['y']+target['h']/2)
            print('CLICKED', target['s'])
        else:
            print('target not found')
        for i in range(8):
            await asyncio.sleep(3)
            print('URL', pg.url[:250])
        txt=await pg.inner_text('body'); print('TEXTLEN', len(txt)); print(txt[:2000])
        await pg.screenshot(path='lens_pw7.png')
        await br.close()
asyncio.run(main())
