import asyncio, re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        await page.goto('https://linktr.ee/isdf', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(8000)
        html=await page.content(); open('/tmp/lt_isdf.html','w',encoding='utf-8').write(html)
        txt=await page.evaluate('document.body.innerText')
        print('title',await page.title(),'txtlen',len(txt))
        print(txt[:1200].replace('\n',' | '))
        links=await page.evaluate("[...document.querySelectorAll('a')].map(a=>[a.innerText.trim().slice(0,60), a.href]).filter(x=>x[1] && !x[1].includes('linktr.ee/?') && !x[1].includes('/s/about') && !x[1].includes('privacy'))")
        for l in links[:30]: print(' link', l)
        for m in re.finditer(r'BYPASS_CTF\{[^}]*\}|BYPASS\{[^}]*\}', html+txt): print('FLAGHIT',m.group(0))
        await b.close()
asyncio.run(main())
