import asyncio, json
from playwright.async_api import async_playwright
IMG='/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg'
async def dump(pg, tag):
    txt=await pg.inner_text('body')
    open(f'lens_{tag}.txt','w').write(txt)
    open(f'lens_{tag}_url.txt','w').write(pg.url)
    print(f'== {tag} URL', pg.url[:220], 'len', len(txt))
    print(txt[:2500])
    links=await pg.evaluate('''()=>[...document.querySelectorAll('a')].map(e=>({h:e.href,t:(e.innerText||'').trim().replace(/\\s+/g,' ').slice(0,90)})).filter(d=>d.h&&d.t)''')
    open(f'lens_{tag}_links.json','w').write(json.dumps(links,indent=1))
    for d in links:
        if any(k in d['h'] for k in ['facebook','commons.wikimedia','brooklynmuseum','alamy','wsj','nytimes','asiasociety','flickr','instagram','twitter','x.com','pinterest','tripadvisor','google.com/maps','artsandculture']):
            print('  LINK', d['t'][:60], '|', d['h'][:180])
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors','--lang=en-US'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        await pg.goto('https://lens.google.com/',wait_until='domcontentloaded',timeout=60000)
        await asyncio.sleep(3)
        files=await pg.query_selector_all('input[type=file]')
        await files[1].set_input_files(IMG)
        ok=False
        for i in range(10):
            await asyncio.sleep(2)
            if '/search?' in pg.url and 'sorry' not in pg.url:
                ok=True; break
        print('after upload ok=',ok,'URL',pg.url[:200])
        if not ok:
            print((await pg.inner_text('body'))[:500]); await br.close(); return
        await asyncio.sleep(6)
        await dump(pg,'all')
        await pg.screenshot(path='lens_all.png')
        # click Exact matches tab via JS on smallest matching element
        res=await pg.evaluate('''()=>{
          const names=['Kết quả khớp chính xác','Exact matches','Hình ảnh trùng khớp','Visual matches'];
          const els=[...document.querySelectorAll('a,button,[role=tab],div,span')];
          for(const nm of names){
            const hits=els.filter(e=>{const r=e.getBoundingClientRect(); return r.width>0&&r.height>0&&(e.innerText||'').trim()===nm;});
            if(hits.length){hits.sort((a,b)=>a.getBoundingClientRect().width-b.getBoundingClientRect().width); hits[0].click(); return nm;}
          }
          return null;}''')
        print('TAB CLICK', res)
        await asyncio.sleep(6)
        await dump(pg,'exact')
        await pg.screenshot(path='lens_exact2.png')
        await br.close()
asyncio.run(main())
