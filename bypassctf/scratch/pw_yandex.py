import asyncio, sys, urllib.parse
from playwright.async_api import async_playwright
async def main(q):
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1366,'height':900})
        pg=await ctx.new_page()
        url='https://yandex.com/search/?text='+urllib.parse.quote(q)
        await pg.goto(url,wait_until='domcontentloaded',timeout=45000)
        await asyncio.sleep(6)
        print('URL',pg.url[:150]); print('TITLE',await pg.title())
        txt=await pg.inner_text('body')
        open('/tmp/yx.txt','w').write(txt)
        print(txt[:2500])
        await br.close()
asyncio.run(main(sys.argv[1]))
