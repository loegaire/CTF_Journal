import asyncio, re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        try: await page.goto('https://www.101soundboards.com/search?q=the+last+of+us', wait_until='domcontentloaded', timeout=45000)
        except Exception as e: print('err',e)
        await page.wait_for_timeout(9000)
        print('title', await page.title(), 'len', len(await page.content()))
        txt=await page.evaluate('document.body.innerText')
        print(txt[:400].replace('\n',' | '))
        links=await page.evaluate("[...document.querySelectorAll('a')].map(a=>[a.innerText.trim().slice(0,70), a.href]).filter(x=>x[1].includes('101soundboards'))")
        for l in links[:30]: print(' link', l)
        open('/tmp/101_pw.html','w',encoding='utf-8').write(await page.content())
        await b.close()
asyncio.run(main())
