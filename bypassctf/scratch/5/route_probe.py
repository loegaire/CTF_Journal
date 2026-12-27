import asyncio, json
from playwright.async_api import async_playwright
async def main():
    cookies=json.load(open('/home/thinh/ctf/bypassctf/dumps/session_cookies_auth.json'))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled","--ignore-certificate-errors"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36', ignore_https_errors=True)
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        await ctx.add_cookies(cookies)
        page=await ctx.new_page()
        await page.goto('https://bypassctf.isdf.tech/', wait_until='domcontentloaded', timeout=60000)
        await page.wait_for_timeout(3000)
        print("URL", page.url, "title", await page.title()); print("has briefing", await page.evaluate("!!document.querySelector('#briefing')")); print("body", (await page.evaluate("document.body.innerText"))[:200])
        await page.wait_for_timeout(1500)
        out=await page.evaluate("""() => {
          const tr=document.querySelector('.routeTrace');
          const pts=tr?.querySelector('polyline')?.getAttribute('points');
          const gs=[...tr.querySelectorAll('g')].map(g=>({t:g.getAttribute('transform'), txt:g.querySelector('text')?.textContent}));
          const c=document.querySelector('.map canvas');
          return {pts, gs, canvas: c? {w:c.width,h:c.height,cw:c.clientWidth,ch:c.clientHeight}:null, vb: tr?.getAttribute('viewBox')};
        }""")
        print(json.dumps(out, indent=1))
        await b.close()
asyncio.run(main())
