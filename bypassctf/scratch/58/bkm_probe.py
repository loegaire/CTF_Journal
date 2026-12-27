import asyncio, re, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        await page.goto('https://www.brooklynmuseum.org/objects/113653', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(7000)
        html=await page.content(); txt=await page.evaluate('document.body.innerText')
        open('bkm_113653.html','w',encoding='utf-8').write(html); open('bkm_113653.txt','w',encoding='utf-8').write(txt)
        print('title',(await page.title())[:100],'len',len(html),'txt',len(txt))
        print(txt[:1500].replace('\n',' | '))
        for kw in ('Photo','photo','Photographer','Credit','credit','Date','2022','Grossman'):
            for m in list(re.finditer(kw, txt))[:3]:
                print(' ',kw,'::',txt[max(0,m.start()-60):m.start()+140].replace('\n',' | '))
        await b.close()
asyncio.run(main())
