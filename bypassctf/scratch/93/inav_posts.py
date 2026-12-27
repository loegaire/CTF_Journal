import asyncio, json, re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True, args=["--no-sandbox","--disable-blink-features=AutomationControlled"])
        ctx=await b.new_context(viewport={'width':1366,'height':900}, locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        page=await ctx.new_page()
        reqbody={}
        def on_req(r):
            if '/api/v1/web/profile' in r.url and r.method=='POST':
                reqbody['data']=r.post_data
        page.on('request', on_req)
        await page.goto('https://instanavigation.net/', wait_until='domcontentloaded', timeout=45000)
        await page.wait_for_timeout(4000)
        inputs=await page.query_selector_all('input')
        await inputs[0].fill('bypass_ctf'); await inputs[0].press('Enter')
        await page.wait_for_timeout(9000)
        print('captured body:', (reqbody.get('data') or '')[:300])
        if 'data' in reqbody:
            d=json.loads(reqbody['data'])
            d['user_posts']=True; d['user_stories']=False; d['user_highlights']=False
            res=await page.evaluate("""async (body) => {
              const r = await fetch('/api/v1/web/profile', {method:'POST', headers:{'content-type':'application/json'}, body: JSON.stringify(body)});
              return {status:r.status, text:(await r.text()).slice(0,200000)};
            }""", d)
            print('status', res['status'], 'len', len(res['text']))
            open('inav_posts_resp.json','w').write(res['text'])
            print(res['text'][:600])
            print('flag?', re.findall(r'BYPASS_CTF\{[^}]*\}', res['text']))
        await b.close()
asyncio.run(main())
