import asyncio, re, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        hits=[]
        async def on_resp(resp):
            u=resp.url
            if 'unstop' in u and ('api' in u or 'json' in u or 'opportunit' in u or 'competition' in u or 'attach' in u or 'file' in u):
                try:
                    ct=resp.headers.get('content-type','')
                    body=b'' 
                    if 'json' in ct:
                        body=await resp.body()
                    hits.append((resp.status, ct[:30], len(body), u, body[:200] if body else b''))
                except Exception as e: hits.append((-1,'',0,u,str(e).encode()))
        page.on('response', lambda r: asyncio.create_task(on_resp(r)))
        await page.goto('https://unstop.com/o/Yj1aRyi', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(9000)
        print('hits',len(hits))
        for st,ct,ln,u,body in hits:
            if any(k in u.lower() for k in ('opportunit','competition','hackathon','attach','file','detail')) or b'rulebook' in body.lower():
                print(st,ct,ln,u)
                if b'rulebook' in body.lower(): print('   BODY', body[:300])
        await b.close()
asyncio.run(main())
