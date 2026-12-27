import asyncio
from playwright.async_api import async_playwright
URL='https://barbarousellen.tumblr.com/post/140740753342/head-of-a-guardian-king-kamakura-period-13th'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto(URL,wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(8)
        # screenshot the post image element
        el=pg.locator('img[src*="tumblr_o363glXI9o1qzix81o1"]').first
        try:
            await el.screenshot(path='tumblr_post_img.png')
            print('element screenshot saved')
        except Exception as e: print('el shot err', repr(e)[:150])
        # also full page screenshot
        await pg.screenshot(path='tumblr_page.png', full_page=False)
        # try via CDP request from page context using playwright request
        try:
            r=await ctx.request.get('https://64.media.tumblr.com/9a5d0bf4f9ff3134b388aca246bf4856/tumblr_o363glXI9o1qzix81o1_640.jpg')
            print('ctx.request status', r.status, len(await r.body()))
            open('tumblr_ctx.jpg','wb').write(await r.body())
        except Exception as e: print('ctx req err', repr(e)[:150])
        await br.close()
asyncio.run(main())
