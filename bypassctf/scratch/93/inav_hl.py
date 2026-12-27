import asyncio, re, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        saved=[]
        async def on_resp(resp):
            if '/api/' in resp.url:
                try:
                    body=await resp.body()
                    saved.append((resp.url, body))
                    print('API', resp.url[:120], len(body))
                except Exception as e: print('resp err', e)
        page.on('response', lambda r: asyncio.create_task(on_resp(r)))
        await page.goto('https://instanavigation.net/', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(4000)
        inputs=await page.query_selector_all('input')
        await inputs[0].fill('bypass_ctf'); await inputs[0].press('Enter')
        await page.wait_for_timeout(12000)
        txt=await page.evaluate('document.body.innerText')
        print('TXT:', txt[:400].replace('\n',' | '))
        # click the highlight BYPASS 26-27
        for label in ('BYPASS 26-27','BYPASS 25-26'):
            try:
                loc=page.get_by_text(label, exact=True)
                n=await loc.count()
                print('label',label,'count',n)
                if n:
                    await loc.first.click(timeout=5000)
                    await page.wait_for_timeout(10000)
                    t2=await page.evaluate('document.body.innerText')
                    print('after click',label,'txt:', t2[:300].replace('\n',' | '))
            except Exception as e: print('click err',label,e)
        for u,body in saved:
            fn='inav_'+re.sub(r'[^a-z0-9]+','_',u.split('/api/')[-1])[:40]+'.json'
            open(fn,'wb').write(body); print('saved',fn,len(body))
        await b.close()
asyncio.run(main())
