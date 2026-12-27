import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://www.alamy.com/stock-photo/?name=David+Grossman&pseudoid=5CB10A67-2179-4C20-AEC3-05E04E041119',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(6)
        txt=await pg.inner_text('body')
        open('contributor_rendered.txt','w').write(txt)
        print(txt[:1500])
        await br.close()
asyncio.run(main())
