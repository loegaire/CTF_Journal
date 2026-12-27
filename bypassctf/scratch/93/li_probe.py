import asyncio, re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36', ignore_https_errors=True)
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        try: await page.goto('https://www.linkedin.com/in/bypass-ctf-0980b0391/', wait_until='domcontentloaded', timeout=45000)
        except Exception as e: print('err',e)
        await page.wait_for_timeout(6000)
        html=await page.content(); open('/tmp/li_pw.html','w',encoding='utf-8').write(html)
        print('url',page.url,'title',await page.title(),'len',len(html))
        txt=await page.evaluate('document.body.innerText')
        print(txt[:1500])
        for m in re.finditer(r'BYPASS_CTF\{[^}]*\}|flag', txt, re.I):
            print('HIT', txt[max(0,m.start()-80):m.start()+120].replace('\n',' '))
        await b.close()
asyncio.run(main())
