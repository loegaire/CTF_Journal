import asyncio, re, json, html
from playwright.async_api import async_playwright
URL='https://www.alamy.com/head-of-a-buddhist-guardian-13th-century-japan-kamakura-period-cypress-wood-brass-glass-this-is-the-head-of-one-of-the-shitenn-a-buddhist-guardian-king-of-one-of-the-four-cardinal-directions-during-the-kamakura-period-1185-1333-when-this-sculpture-was-made-buddhist-sculpture-reached-its-most-expressive-point-in-japan-sculptures-like-this-would-protect-the-temple-from-enemies-of-the-religion-image477935168.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        await page.goto(URL, wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(8000)
        htmlc=await page.content()
        open('alamy_image_page.html','w',encoding='utf-8').write(htmlc)
        txt=await page.evaluate('document.body.innerText')
        open('alamy_image_page.txt','w',encoding='utf-8').write(txt)
        print('title', (await page.title())[:100], 'urllen', len(page.url), 'txtlen', len(txt))
        for kw in ('Photographer','photographer','Credit','Contributor','Date taken','taken','Country','Location','Copyright','2JNFR54','RM2JNFR54','477935168'):
            for m in list(re.finditer(kw, txt))[:3]:
                print(' TXT',kw,'::',txt[max(0,m.start()-60):m.start()+160].replace('\n',' | '))
        blocks=re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', htmlc, re.S)
        for b in blocks:
            try: d=json.loads(b)
            except: continue
            st=json.dumps(d)
            if 'Guardian' in st or '2JNFR54' in st.lower():
                print('JSONLD:', json.dumps(d, indent=1)[:3000])
        await b.close()
asyncio.run(main())
