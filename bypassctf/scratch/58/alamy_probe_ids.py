import asyncio, re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        for iid in [491170567, 491170570, 491170571]:
            url=f'https://www.alamy.com/x-image{iid}.html'
            try:
                r=await pg.goto(url,wait_until='domcontentloaded',timeout=45000)
                await asyncio.sleep(3)
                print(iid, 'status', r.status if r else '?', 'final', pg.url[:150], 'title', (await pg.title())[:120])
                html=await pg.content()
                for pat in [r'RMID:([A-Z0-9]+)', r'"byline":"([^"]+)"', r'Date taken:\s*</?[^>]*>?([^<]+)', r'Contributor:\s*([^<]+)']:
                    m=re.findall(pat, html)
                    if m: print('   ', pat, m[:2])
            except Exception as e: print(iid, 'ERR', repr(e)[:100])
        await br.close()
asyncio.run(main())
