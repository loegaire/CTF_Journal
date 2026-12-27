import asyncio, re, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        try:
            await page.goto('https://linktr.ee/Bypass_CTF', wait_until='domcontentloaded', timeout=45000)
        except Exception as e: print('goto err',e)
        await page.wait_for_timeout(9000)
        html=await page.content()
        open('/tmp/lt_pw.html','w',encoding='utf-8').write(html)
        print('title', await page.title(), 'url', page.url, 'len', len(html))
        txt=await page.evaluate('document.body.innerText')
        print('TEXT:', txt[:2000])
        for m in re.finditer(r'BYPASS_CTF\{[^}]*\}|flag', txt, re.I):
            print('HIT', txt[max(0,m.start()-80):m.start()+120].replace('\n',' '))
        links=await page.evaluate("[...document.querySelectorAll('a')].map(a=>[a.innerText.trim().slice(0,60), a.href])")
        for l in links[:40]: print(' link', l)
        await b.close()
asyncio.run(main())
