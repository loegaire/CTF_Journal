import asyncio, re
from playwright.async_api import async_playwright
URLS=['https://unstop.com/o/Yj1aRyi','https://unstop.com/hackathons/bypass-ctf-army-institute-of-technology-ait-pune-1850647']
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        for u in URLS:
            try: await page.goto(u, wait_until='domcontentloaded', timeout=45000)
            except Exception as e: print('err',e)
            await page.wait_for_timeout(8000)
            html=await page.content(); print('====',u,'->',page.url,'title',await page.title(),'len',len(html))
            txt=await page.evaluate('document.body.innerText')
            print(txt[:300].replace('\n',' | '))
            for m in re.finditer(r'BYPASS_CTF\{[^}]*\}|BYPASS\{[^}]*\}', txt+html):
                print('FLAGHIT', m.group(0))
            for m in re.finditer(r'flag', txt, re.I):
                print(' flagctx', txt[max(0,m.start()-60):m.start()+100].replace('\n',' ')); break
        await b.close()
asyncio.run(main())
