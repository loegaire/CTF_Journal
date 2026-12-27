import asyncio, re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36', ignore_https_errors=True)
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        await page.goto('https://www.linkedin.com/company/isdf-ait/', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(7000)
        # dismiss cookie if present: click Reject
        try:
            await page.click('button:has-text("Reject")', timeout=3000)
        except Exception as e: pass
        await page.wait_for_timeout(2000)
        txt=await page.evaluate('document.body.innerText')
        html=await page.content()
        open('li_company.txt','w',encoding='utf-8').write(txt)
        open('li_company.html','w',encoding='utf-8').write(html)
        print('txtlen',len(txt),'htmllen',len(html))
        for m in re.finditer(r'BYPASS_CTF\{[^}]*\}|BYPASS\{[^}]*\}', txt+html): print('FLAGHIT',m.group(0))
        for m in re.finditer(r'flag', txt, re.I):
            print(' flagctx:', txt[max(0,m.start()-80):m.start()+120].replace('\n',' | '))
        print('---- first part:'); print(txt[:1500])
        await b.close()
asyncio.run(main())
