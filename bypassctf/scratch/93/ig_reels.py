import asyncio, re, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        for u in ('https://www.instagram.com/bypass_ctf/reels/','https://www.instagram.com/bypass_ctf/tagged/'):
            try: await page.goto(u, wait_until='domcontentloaded', timeout=45000)
            except Exception as e: print('err',e)
            await page.wait_for_timeout(7000)
            html=await page.content()
            print('====',u,'title',await page.title(),'len',len(html))
            open('/tmp/ig_'+u.rstrip('/').split('/')[-1]+'.html','w',encoding='utf-8').write(html)
            for m in re.finditer(r'"code":"([A-Za-z0-9_-]+)"', html):
                pass
            codes=sorted(set(re.findall(r'"code":"([A-Za-z0-9_-]{8,})"', html)))
            print('codes',len(codes),codes[:30])
            txt=await page.evaluate('document.body.innerText')
            print('txt',txt[:400].replace('\n',' | '))
            for m in re.finditer(r'BYPASS_CTF\{[^}]*\}|BYPASS\{[^}]*\}', html+txt): print('FLAGHIT',m.group(0))
        await b.close()
asyncio.run(main())
