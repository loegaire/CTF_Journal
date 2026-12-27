import asyncio, re, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        saved={}
        async def on_resp(resp):
            if '/api/v1/web/profile' in resp.url:
                try:
                    body=await resp.body()
                    saved['profile']=body
                    print('GOT profile response', len(body))
                except Exception as e: print('resp err', e)
        page.on('response', lambda r: asyncio.create_task(on_resp(r)))
        await page.goto('https://instanavigation.net/', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(4000)
        inputs=await page.query_selector_all('input')
        await inputs[0].fill('isdf_ait'); await inputs[0].press('Enter')
        await page.wait_for_timeout(15000)
        if 'profile' in saved:
            open('inav_profile_isdf.json','wb').write(saved['profile'])
            txt=saved['profile'].decode('utf-8','replace')
            print('len', len(txt))
            print(txt[:1500])
            for m in re.finditer(r'BYPASS_CTF\{[^}]*\}', txt): print('FLAGHIT', m.group(0))
            # list urls
            urls=sorted(set(re.findall(r'https?:\\?/\\?/[^"\\ ]+', txt)))
            for u in urls[:40]: print(' url', u[:160])
        else:
            print('no profile response captured')
        await b.close()
asyncio.run(main())
