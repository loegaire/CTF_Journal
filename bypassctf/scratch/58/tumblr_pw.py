import asyncio, base64, re
from playwright.async_api import async_playwright
URL='https://barbarousellen.tumblr.com/post/140740753342/head-of-a-guardian-king-kamakura-period-13th'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto(URL,wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(8)
        print('URL', pg.url[:200]); print('TITLE', (await pg.title())[:200])
        txt=await pg.inner_text('body'); print('TEXT', txt[:600].replace('\n',' | '))
        imgs=await pg.eval_on_selector_all('img','els=>els.map(e=>e.currentSrc||e.src).filter(u=>u.includes("media.tumblr"))')
        print('IMGS', imgs[:5])
        # download largest via JS fetch
        for i,u in enumerate(imgs[:3]):
            try:
                data=await pg.evaluate('''async (u)=>{const r=await fetch(u); const b=await r.arrayBuffer(); let s=''; const a=new Uint8Array(b); for(let i=0;i<a.length;i++) s+=String.fromCharCode(a[i]); return btoa(s);}''', u)
                open(f'tumblr_img{i}.jpg','wb').write(base64.b64decode(data))
                print('saved', i, u[:120], len(data))
            except Exception as e: print('dl err', repr(e)[:100])
        await pg.screenshot(path='tumblr_post.png')
        await br.close()
asyncio.run(main())
