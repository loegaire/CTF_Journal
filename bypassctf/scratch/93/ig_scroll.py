import asyncio, re, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        posts=set()
        caps={}
        async def scan():
            html=await page.content()
            for m in re.finditer(r'BYPASS_CTF\{[^}]*\}|BYPASS\{[^}]*\}', html):
                print('FLAGHIT', m.group(0))
            for m in re.finditer(r'"caption"\s*:\s*\{"text"\s*:\s*"((?:[^"\\]|\\.)*)"', html):
                try: t=json.loads('"'+m.group(1)+'"')
                except: t=m.group(1)
                caps.setdefault(t[:60], t)
            for m in re.finditer(r'/(?:p|reel)/([A-Za-z0-9_-]+)', html):
                posts.add(m.group(1))
        await page.goto('https://www.instagram.com/bypass_ctf/', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(6000)
        await scan()
        for i in range(8):
            await page.mouse.wheel(0, 4000)
            await page.wait_for_timeout(2500)
            await scan()
            print('scroll',i,'posts',len(posts),'caps',len(caps))
        print('TOTAL posts',len(posts),'caps',len(caps))
        for k,t in caps.items():
            if re.search(r'flag|BYPASS', t, re.I): print('CAP>>',t[:400].replace('\n',' / '))
        json.dump(sorted(posts), open('/tmp/ig_posts.json','w'))
        json.dump(list(caps.values()), open('/tmp/ig_caps.json','w'))
        await b.close()
asyncio.run(main())
