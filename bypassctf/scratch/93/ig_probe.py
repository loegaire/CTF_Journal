import asyncio, re, json
from playwright.async_api import async_playwright
async def grab(page, url, out):
    await page.goto(url, wait_until='domcontentloaded', timeout=45000)
    await page.wait_for_timeout(6000)
    html=await page.content()
    open(out,'w',encoding='utf-8').write(html)
    title=await page.title()
    desc=await page.evaluate("document.querySelector('meta[property=\"og:description\"]')?.content || document.querySelector('meta[name=\"description\"]')?.content || ''")
    print('URL',url,'title',title)
    print('DESC:',desc[:400])
    links=sorted(set(re.findall(r'/(?:p|reel|tv)/[A-Za-z0-9_-]+', html)))
    print('POSTLINKS:',links[:30])
    for kw in ('BYPASS_CTF{','biography','edge_followed_by','full_name'):
        i=html.find(kw)
        print('  kw',kw,'at',i, html[max(0,i-80):i+160].replace('\n',' ') if i>=0 else '')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        for user in ('bypass_ctf','isdf_ait'):
            await grab(page, f'https://www.instagram.com/{user}/', f'/tmp/ig_{user}_pw.html')
        await b.close()
asyncio.run(main())
