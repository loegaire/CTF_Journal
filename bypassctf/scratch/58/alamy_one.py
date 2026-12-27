import asyncio, re, json, sys
from playwright.async_api import async_playwright
async def main():
    q=sys.argv[1]
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://www.alamy.com/search.html?qt='+q.replace(' ','%20'),wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(6)
        html=await pg.content(); txt=await pg.inner_text('body')
        tag=sys.argv[2] if len(sys.argv)>2 else 'one'
        open(f'alamy_{tag}.html','w').write(html); open(f'alamy_{tag}.txt','w').write(txt)
        print('TEXTLEN',len(txt))
        # print lines around search results
        lines=[l.strip() for l in txt.splitlines() if l.strip()]
        for i,l in enumerate(lines):
            if 'Stock Photos and Images' in l or 'imageId' in l or re.match(r'^[A-Z0-9]{6,}$', l): print(i, l[:150])
        ids=sorted(set(re.findall(r'2[A-Z0-9]{5}', html)))
        print('IDS sample', ids[:40])
        # try /image-details/ links
        links=sorted(set(re.findall(r'/image-details/[^"\'\\]+', html)))[:20]
        for l in links: print('LINK', l[:160])
        await br.close()
asyncio.run(main())
