import asyncio, re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        q='https://www.alamy.com/search.html?qt=head%20of%20a%20buddhist%20guardian%20brooklyn%20museum'
        try:
            await pg.goto(q,wait_until='domcontentloaded',timeout=60000)
            await asyncio.sleep(6)
            print('TITLE',await pg.title())
            txt=await pg.inner_text('body')
            open('alamy_search_rendered.txt','w').write(txt)
            html=await pg.content(); open('alamy_search_rendered.html','w').write(html)
            # extract image IDs and bylines
            refs=re.findall(r'"ref":"([A-Z0-9]{6,})"', html)
            print('refs', sorted(set(refs))[:20])
            by=re.findall(r'"byline":"([^"]+)"', html)
            print('bylines', sorted(set(by))[:20])
            print(txt[:800])
        except Exception as e:
            print('ERR',repr(e))
        await br.close()
asyncio.run(main())
