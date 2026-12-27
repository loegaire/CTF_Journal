import asyncio, re
from playwright.async_api import async_playwright
URLS=['https://www.alamy.com/image-details-popup.asp?imageid=2JNFR54','https://www.alamy.com/search/imageresults.aspx?qt=2JNFR54','https://www.alamy.com/stock-photo-2JNFR54.html']
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        for u in URLS:
            try: await page.goto(u, wait_until='domcontentloaded', timeout=45000)
            except Exception as e: print('err',e)
            await page.wait_for_timeout(7000)
            html=await page.content(); txt=await page.evaluate('document.body.innerText')
            print('====',u,'->',page.url,'title',(await page.title())[:80],'len',len(html),'txt',len(txt))
            print(txt[:600].replace('\n',' | '))
            for kw in ('Photographer','Contributor','Date taken','Country','Location','2JNFR54'):
                for m in list(re.finditer(kw, txt))[:2]:
                    print('  ',kw,'::',txt[max(0,m.start()-80):m.start()+160].replace('\n',' | '))
            open('/tmp/alamy_pw_'+re.sub(r'[^a-z0-9]+','_',u.split('alamy.com/')[1])[:40]+'.html','w',encoding='utf-8').write(html)
        await b.close()
asyncio.run(main())
