import asyncio, json, requests
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def main():
    s=requests.Session()
    headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36','Accept-Language':'en-US,en;q=0.9'}
    img=open(IMG,'rb').read()
    r=s.post('https://lens.google.com/v3/upload',files={'encoded_image':('unknown_img.jpeg',img,'image/jpeg')},data={'image_content':''},headers=headers,allow_redirects=False,timeout=30)
    loc=r.headers.get('location'); print('loc host',loc[:120]); print('cookies',[(c.name,c.domain) for c in s.cookies])
    cookies=[{'name':c.name,'value':c.value,'domain':c.domain,'path':c.path or '/'} for c in s.cookies]
    async with async_playwright() as p:
        browser=await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=False,
            args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
        ctx=await browser.new_context(viewport={'width':1400,'height':1000},
            user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36',
            locale='en-US')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        if cookies: await ctx.add_cookies(cookies)
        page=await ctx.new_page()
        await page.goto(loc, wait_until='domcontentloaded', timeout=60000)
        await asyncio.sleep(8)
        print('TITLE',await page.title()); print('URL',page.url[:200])
        text=await page.inner_text('body')
        print('TEXT len',len(text)); print(text[:5000])
        html=await page.content(); open('scratch/58/lens_rendered.html','w').write(html)
        await page.screenshot(path='scratch/58/lens_rendered.png', full_page=True)
        # collect links
        links=await page.eval_on_selector_all('a', 'els=>els.map(e=>[e.innerText.trim(), e.href])')
        print('links',len(links))
        for t,h in links[:80]:
            if t or 'url' in h: print('LINK',repr(t[:80]),h[:250])
        await browser.close()
asyncio.run(main())
