import asyncio, re, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        await page.goto('https://unstop.com/o/Yj1aRyi', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(8000)
        html=await page.content()
        open('/tmp/unstop_pw.html','w',encoding='utf-8').write(html)
        txt=await page.evaluate('document.body.innerText')
        open('/tmp/unstop_txt.txt','w',encoding='utf-8').write(txt)
        print('len txt',len(txt))
        for m in re.finditer(r'BYPASS_CTF\{[^}]*\}|BYPASS\{[^}]*\}|\bflag\b', txt, re.I):
            print('HIT:', txt[max(0,m.start()-100):m.start()+140].replace('\n',' | '))
        links=await page.evaluate("[...document.querySelectorAll('a')].map(a=>[a.innerText.trim().slice(0,50), a.href]).filter(x=>x[1] && !x[1].includes('unstop.com/'))")
        for l in links[:40]: print(' extlink', l)
        # organizer links
        org=await page.evaluate("[...document.querySelectorAll('a')].map(a=>a.href).filter(h=>h.includes('/organisations/')||h.includes('/clubs/')||h.includes('/user/')||h.includes('@'))")
        print('org links', sorted(set(org))[:20])
        await b.close()
asyncio.run(main())
