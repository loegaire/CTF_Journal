import asyncio, json, re
from playwright.async_api import async_playwright
QUERIES=['Head of a Guardian','Head of a Guardian King','Buddhist guardian Brooklyn Museum','Kamakura guardian Brooklyn','Brooklyn Museum guardian Kamakura','Shitenno Brooklyn Museum','guardian king Kamakura head','Brooklyn Museum 86.21']
async def main():
    allitems={}
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        for q in QUERIES:
            try:
                await pg.goto('https://www.flickr.com/search/?text='+q.replace(' ','%20'),wait_until='domcontentloaded',timeout=60000)
                await asyncio.sleep(4)
                for i in range(3): await pg.mouse.wheel(0,3000); await asyncio.sleep(1.2)
                items=await pg.evaluate('''()=>{
                  const out=[]; const seen=new Set();
                  for(const a of document.querySelectorAll('a[href*="/photos/"]')){
                    const m=a.href.match(/photos\\/([^/]+)\\/(\\d+)/); if(!m) continue;
                    const key=m[1]+'/'+m[2]; if(seen.has(key)) continue; seen.add(key);
                    out.push({key, t:(a.getAttribute('aria-label')||a.innerText||'').trim().replace(/\\s+/g,' ').slice(0,90)});
                  }
                  return out;}''')
                print('Q',q,'items',len(items))
                new=[it['key'] for it in items if it['key'] not in allitems]
                for it in items:
                    allitems.setdefault(it['key'], {'t':it['t'],'q':[]})['q'].append(q)
                print('  new', len(new))
            except Exception as e: print('ERR',q,repr(e)[:100])
        await br.close()
    json.dump(allitems, open('flickr_all_items.json','w'), indent=1)
    print('TOTAL', len(allitems))
    for k,v in list(allitems.items())[:80]: print(k, '|', v['t'][:70])
asyncio.run(main())
