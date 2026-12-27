import asyncio, re, sys, json
from playwright.async_api import async_playwright
async def main():
    url=sys.argv[1]; tag=sys.argv[2]
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto(url,wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(6)
        for sel in ['button:has-text("Accept")','#onetrust-accept-btn-handler','button:has-text("Accept All")']:
            try: await pg.click(sel, timeout=2000); break
            except Exception: pass
        await asyncio.sleep(2)
        html=await pg.content(); txt=await pg.inner_text('body')
        open(f'alamy_{tag}.html','w').write(html); open(f'alamy_{tag}.txt','w').write(txt)
        print('TITLE', (await pg.title())[:200])
        print('TEXT', txt[:1200].replace('\n',' | '))
        for pat in [r'"byline":"([^"]+)"', r'"contributor":"([^"]+)"', r'"dateTaken":"([^"]+)"', r'"dateCreated":"([^"]+)"', r'"country":"([^"]+)"', r'"location":"([^"]+)"', r'"credit":"([^"]+)"']:
            m=re.findall(pat,html)
            if m: print(pat, sorted(set(m))[:5])
        imgs=await pg.eval_on_selector_all('img','els=>els.map(e=>e.currentSrc||e.src).filter(u=>u.includes("alamy"))')
        for u in sorted(set(imgs))[:10]: print('IMG', u[:160])
        await br.close()
asyncio.run(main())
