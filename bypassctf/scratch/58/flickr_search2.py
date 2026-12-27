import asyncio, json, sys
from playwright.async_api import async_playwright
async def main():
    q=sys.argv[1] if len(sys.argv)>1 else 'Head of a Guardian Brooklyn Museum'
    tag=sys.argv[2] if len(sys.argv)>2 else 'q'
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        url='https://www.flickr.com/search/?text='+q.replace(' ','%20')
        await pg.goto(url,wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(5)
        for i in range(6):
            await pg.mouse.wheel(0,3000); await asyncio.sleep(1.5)
        html=await pg.content()
        open(f'flickr_{tag}.html','w').write(html)
        items=await pg.evaluate('''()=>{
          const out=[]; const seen=new Set();
          for(const a of document.querySelectorAll('a[href*="/photos/"]')){
            const m=a.href.match(/photos\\/([^/]+)\\/(\\d+)/); if(!m) continue;
            const key=m[1]+'/'+m[2]; if(seen.has(key)) continue; seen.add(key);
            let html=a.outerHTML;
            let srcs=[...a.querySelectorAll('img')].map(i=>i.currentSrc||i.src||i.getAttribute('data-src')||'');
            let bgs=[...a.querySelectorAll('*')].map(e=>getComputedStyle(e).backgroundImage).filter(b=>b&&b.includes('url('));
            out.push({key, href:a.href.split('?')[0], srcs, bgs:bgs.slice(0,2), html:html.slice(0,400)});
          }
          return out;}''')
        print('ITEMS', len(items))
        for it in items[:5]: print(json.dumps(it)[:500])
        json.dump({'q':q,'url':pg.url,'items':items}, open(f'flickr_items_{tag}.json','w'), indent=1)
        await br.close()
asyncio.run(main())
