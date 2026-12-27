import asyncio, re, sys
from playwright.async_api import async_playwright
async def main():
    q=sys.argv[1]; tag=sys.argv[2]
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://www.alamy.com/search.html?qt='+q.replace(' ','%20'),wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(5)
        for sel in ['button:has-text("Accept")','#onetrust-accept-btn-handler','button:has-text("Accept All")']:
            try: await pg.click(sel, timeout=2000); print('cookie accepted'); break
            except Exception: pass
        for i in range(4):
            await pg.mouse.wheel(0,2500); await asyncio.sleep(2)
        await asyncio.sleep(3)
        html=await pg.content(); txt=await pg.inner_text('body')
        open(f'alamy_{tag}.html','w').write(html); open(f'alamy_{tag}.txt','w').write(txt)
        print('TEXTLEN',len(txt))
        hrefs=await pg.eval_on_selector_all('a','els=>els.map(e=>e.href)')
        import urllib.parse
        res=[]
        for h in hrefs:
            if 'alamy.com' in h and ('.html' in h) and any(k in h.lower() for k in ['guardian','buddhist','kamakura','brooklyn','shitenn','head-of']):
                res.append(h.split('?')[0])
        for r in sorted(set(res)): print('RES', r[:220])
        lines=[l.strip() for l in txt.splitlines() if l.strip()]
        for i,l in enumerate(lines):
            if re.search(r'Stock Photos and Images\s*\(\d+\)', l): print('TOTAL', l[:150])
        await br.close()
asyncio.run(main())
