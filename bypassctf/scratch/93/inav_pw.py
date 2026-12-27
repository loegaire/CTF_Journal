import asyncio, re, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        reqs=[]
        page.on('request', lambda r: reqs.append((r.method, r.url, r.post_data)) if any(k in r.url for k in ('api','story','stories','highlight','ig','instagram')) else None)
        await page.goto('https://instanavigation.net/', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(5000)
        print('title', await page.title())
        # find input
        inputs=await page.query_selector_all('input')
        print('inputs', len(inputs), [await i.get_attribute('placeholder') for i in inputs][:5])
        if inputs:
            await inputs[0].fill('bypass_ctf')
            await inputs[0].press('Enter')
            await page.wait_for_timeout(8000)
        print('url now', page.url)
        html=await page.content()
        open('/tmp/inav_res.html','w',encoding='utf-8').write(html)
        txt=await page.evaluate('document.body.innerText')
        print('txt:', txt[:800].replace('\n',' | '))
        for m in re.finditer(r'BYPASS_CTF\{[^}]*\}', html+txt): print('FLAGHIT', m.group(0))
        print('network:', len(reqs))
        for r in reqs[:30]: print('  ', r[0], r[1][:150], (r[2] or '')[:100])
        await b.close()
asyncio.run(main())
