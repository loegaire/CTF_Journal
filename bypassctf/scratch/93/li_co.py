import asyncio, re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36', ignore_https_errors=True)
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        for u in ('https://www.linkedin.com/company/isdf-ait/','https://www.linkedin.com/company/isdf-ait/posts/','https://www.linkedin.com/in/bypass-ctf-0980b0391/'):
            try: await page.goto(u, wait_until='domcontentloaded', timeout=40000)
            except Exception as e: print('err',e)
            await page.wait_for_timeout(5000)
            html=await page.content()
            txt=await page.evaluate('document.body.innerText')
            print('====',u,'->',page.url,'title',(await page.title())[:80],'len',len(html),'txtlen',len(txt))
            print(txt[:300].replace('\n',' | '))
            for m in re.finditer(r'BYPASS_CTF\{[^}]*\}|BYPASS\{[^}]*\}', html+txt): print('FLAGHIT',m.group(0))
            for m in re.finditer(r'flag', txt, re.I):
                print(' flagctx', txt[max(0,m.start()-60):m.start()+100].replace('\n',' ')); break
            # save
            open('/tmp/li_'+re.sub(r'[^a-z0-9]+','_',u.split('linkedin.com/')[1])[:30]+'.html','w',encoding='utf-8').write(html)
        await b.close()
asyncio.run(main())
