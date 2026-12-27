import asyncio, json
from playwright.async_api import async_playwright

async def main():
    cookies=json.load(open('/home/thinh/ctf/bypassctf/dumps/session_cookies_auth.json'))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled","--ignore-certificate-errors","--autoplay-policy=no-user-gesture-required"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36', ignore_https_errors=True)
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        await ctx.add_cookies(cookies)
        page=await ctx.new_page()
        logs=[]
        page.on('console', lambda m: logs.append(('console',m.type,m.text[:200])))
        page.on('pageerror', lambda e: logs.append(('pageerror',str(e)[:200])))
        reqs=[]
        page.on('request', lambda r: reqs.append(r.url))
        await page.goto('https://bypassctf.isdf.tech/event-2612/', wait_until='domcontentloaded', timeout=60000)
        await page.wait_for_timeout(4000)
        info=await page.evaluate("""() => ({
          title: document.title, url: location.href,
          rail: (()=>{const r=document.getElementById('rail'); return r?{now:r.getAttribute('aria-valuenow'), has:true}:{has:false}})(),
          sh: document.documentElement.scrollHeight, ih: innerHeight,
          audio: !!document.querySelector('audio'), music: !!document.getElementById('menu-music'),
          sections: [...document.querySelectorAll('section,header,footer')].map(e=>e.id||e.className).slice(0,40)
        })""")
        print(json.dumps(info, indent=1))
        # scroll stepwise and observe
        H=info['sh']; steps=10
        seen=[]
        for i in range(steps+1):
            y=int((H-900)*i/steps)
            await page.evaluate("y=>scrollTo(0,y)", y)
            await page.wait_for_timeout(500)
            st=await page.evaluate("""() => ({
              y:scrollY, now:(document.getElementById('rail')||{}).getAttribute?.('aria-valuenow'),
              fill:(document.getElementById('rail')||{style:{}}).style?.getPropertyValue?.('--fill'),
              vis:[...document.querySelectorAll('body *')].filter(e=>{const cs=getComputedStyle(e); const r=e.getBoundingClientRect(); return r.top>=0 && r.top<innerHeight && r.width>50 && cs.visibility!=='hidden' && cs.display!=='none' && e.children.length===0 && (e.innerText||'').trim().length>0}).map(e=>(e.innerText||'').trim().slice(0,60)).slice(0,12)
            })""")
            print(i, st['y'], st['now'], st['fill'], '|', st['vis'][:6])
        print('---- scroll up')
        for y in (int((H-900)*0.5), 0):
            await page.evaluate("y=>scrollTo(0,y)", y); await page.wait_for_timeout(700)
            st=await page.evaluate("({y:scrollY, now:(document.getElementById('rail')||{}).getAttribute?.('aria-valuenow'), fill:(document.getElementById('rail')||{style:{}}).style?.getPropertyValue?.('--fill')})")
            print(st)
        print('---- logs', logs[:20])
        print('---- reqs', [r for r in reqs if 'bypassctf' in r][-15:])
        await page.screenshot(path='/tmp/hp_end.png', full_page=False)
        await b.close()
asyncio.run(main())
