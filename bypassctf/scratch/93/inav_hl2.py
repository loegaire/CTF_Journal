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
            if 'highlight-stories' in resp.url:
                try:
                    body=await resp.body(); saved.append((resp.url, body)); print('HL resp', len(body))
                except Exception as e: print('err',e)
        page.on('response', lambda r: asyncio.create_task(on_resp(r)))
        await page.goto('https://instanavigation.net/', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(4000)
        inputs=await page.query_selector_all('input')
        await inputs[0].fill('bypass_ctf'); await inputs[0].press('Enter')
        await page.wait_for_timeout(11000)
        for label in ('BYPASS 26-27','BYPASS 25-26'):
            loc=page.get_by_text(label, exact=True)
            if await loc.count():
                await loc.first.click(timeout=5000); await page.wait_for_timeout(9000)
        for idx,(u,body) in enumerate(saved):
            open(f'inav_hl_{idx}.json','wb').write(body)
            try:
                d=json.loads(body)
                print('==== hl',idx,'keys',list(d.keys()) if isinstance(d,dict) else type(d))
                print(json.dumps(d, indent=1)[:800])
            except Exception as e: print('parse err',e)
        await b.close()
asyncio.run(main())
