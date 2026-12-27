import asyncio, json, sys
from playwright.async_api import async_playwright
async def main():
    q=sys.argv[1] if len(sys.argv)>1 else 'Head of a Guardian Brooklyn Museum'
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        url='https://www.flickr.com/search/?text='+q.replace(' ','%20')
        await pg.goto(url,wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(5)
        # accept cookie banner if any
        for sel in ['button:has-text("Accept")','button:has-text("OK")','#cookie-banner button']:
            try: await pg.click(sel, timeout=2000); break
            except Exception: pass
        for i in range(4):
            await pg.mouse.wheel(0,3000); await asyncio.sleep(2)
        print('URL', pg.url[:200])
        txt=await pg.inner_text('body')
        print('TEXTLEN',len(txt)); print(txt[:800])
        items=await pg.evaluate('''()=>{
          const out=[]; const seen=new Set();
          for(const a of document.querySelectorAll('a[href*="/photos/"]')){
            const m=a.href.match(/photos\\/([^/]+)\\/(\\d+)/); if(!m) continue;
            const key=m[1]+'/'+m[2]; if(seen.has(key)) continue; seen.add(key);
            let img=a.querySelector('img'); let src=img?(img.src||img.getAttribute('data-src')||''):'';
            let t=(img?(img.alt||''):'')||(a.innerText||'').trim().slice(0,80);
            out.push({key, href:a.href.split('?')[0], src, t:t.replace(/\\s+/g,' ').slice(0,80)});
          }
          return out;}''')
        print('ITEMS', len(items))
        for it in items[:40]: print(it['key'], '|', it['t'][:50], '|', it['src'][:100])
        json.dump({'q':q,'url':pg.url,'items':items}, open('flickr_search_'+str(abs(hash(q))%100000)+'.json','w'), indent=1)
        await pg.screenshot(path='flickr_search.png')
        await br.close()
asyncio.run(main())
