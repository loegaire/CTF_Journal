import asyncio, sys, urllib.parse
from playwright.async_api import async_playwright
async def run(engine, q):
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1366,'height':900})
        pg=await ctx.new_page()
        if engine=='google':
            url='https://www.google.com/search?q='+urllib.parse.quote(q)+'&hl=en&num=20'
        elif engine=='bing':
            url='https://www.bing.com/search?q='+urllib.parse.quote(q)
        else:
            url='https://search.brave.com/search?q='+urllib.parse.quote(q)
        await pg.goto(url,wait_until='domcontentloaded',timeout=45000)
        await asyncio.sleep(4)
        print('URL',pg.url[:200])
        title=await pg.title(); print('TITLE',title)
        txt=await pg.inner_text('body')
        open('/tmp/pw_'+engine+'.txt','w').write(txt)
        print(txt[:2500])
        await br.close()
eng=sys.argv[1]; q=sys.argv[2]
asyncio.run(run(eng,q))
