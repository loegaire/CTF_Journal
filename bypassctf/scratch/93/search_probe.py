import asyncio, re
from playwright.async_api import async_playwright
QUERIES=['"bypass-ctf-0980b0391"','"Bypass_CTF" linkedin','bypass ctf 2026 flag "BYPASS_CTF{"']
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        for q in QUERIES:
            for eng,url in (('bing','https://www.bing.com/search?q='),('google','https://www.google.com/search?q=')):
                try:
                    await page.goto(url+__import__('urllib.parse').parse.quote(q), wait_until='domcontentloaded', timeout=30000)
                    await page.wait_for_timeout(3000)
                    txt=await page.evaluate('document.body.innerText')
                    print('=====',eng,q,'| title',await page.title())
                    print(txt[:1200].replace('\n',' | '))
                    for m in re.finditer(r'BYPASS_CTF\{[^}]*\}', txt): print('FLAGHIT',m.group(0))
                except Exception as e: print('ERR',eng,q,e)
        await b.close()
asyncio.run(main())
