import asyncio, re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        reqs=[]
        page.on('request', lambda r: reqs.append((r.method, r.url, (r.post_data or '')[:200])) if r.resource_type in ('xhr','fetch') else None)
        await page.goto('https://instanavigation.net/', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(4000)
        inputs=await page.query_selector_all('input')
        await inputs[0].fill('bypass_ctf'); await inputs[0].press('Enter')
        for i in range(6):
            await page.wait_for_timeout(5000)
            txt=await page.evaluate('document.body.innerText')
            html=await page.content()
            print('t+%ds'%((i+1)*5), 'url', page.url, '|', txt[:200].replace('\n',' | '))
            for m in re.finditer(r'BYPASS_CTF\{[^}]*\}', html+txt): print('FLAGHIT', m.group(0))
        open('/tmp/inav_res2.html','w',encoding='utf-8').write(await page.content())
        print('xhr:')
        for m,u,d in reqs[-25:]: print('  ',m,u[:160],d)
        await b.close()
asyncio.run(main())
