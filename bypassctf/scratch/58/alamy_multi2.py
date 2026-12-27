import asyncio, re, json
from playwright.async_api import async_playwright
QUERIES=['Kamakura guardian Brooklyn Museum','Shitenno Brooklyn Museum','guardian head Kamakura Brooklyn','David Grossman Brooklyn Museum guardian','Head of a Guardian Brooklyn','Buddhist guardian head Brooklyn Museum','Brooklyn Museum Kamakura head guardian']
async def main():
    allres={}
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        for q in QUERIES:
            try:
                await pg.goto('https://www.alamy.com/search.html?qt='+q.replace(' ','%20'),wait_until='domcontentloaded',timeout=60000)
                await asyncio.sleep(4)
                try: await pg.click('#onetrust-accept-btn-handler', timeout=1500)
                except Exception: pass
                for i in range(3): await pg.mouse.wheel(0,2000); await asyncio.sleep(1.5)
                hrefs=await pg.eval_on_selector_all('a','els=>els.map(e=>e.href)')
                res=sorted(set(h.split('?')[0] for h in hrefs if 'alamy.com' in h and '.html' in h and 'guardian' in h.lower() and '/stock-photo' not in h))
                txt=await pg.inner_text('body')
                tot=re.search(r'Stock Photos and Images\s*\((\d+)\)', txt)
                print('Q',q,'total',tot.group(1) if tot else '?','hits',len(res))
                for r in res: print('  ', r[:190]); allres.setdefault(r,[]).append(q)
            except Exception as e: print('ERR',q,repr(e)[:100])
        await br.close()
    json.dump(allres, open('alamy_guardian_urls.json','w'), indent=1)
asyncio.run(main())
