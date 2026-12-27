import asyncio, re, json, sys
from playwright.async_api import async_playwright
QUERIES=['Head of a Guardian Brooklyn Museum','Buddhist Guardian Brooklyn Museum','Kamakura guardian Brooklyn Museum','Shitenno Brooklyn Museum','Brooklyn Museum 86.21','Head of a Buddhist Guardian','guardian head Kamakura Brooklyn','David Grossman Brooklyn Museum guardian','Buddhist guardian head 13th century Japan']
async def main():
    out={}
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        for q in QUERIES:
            url='https://www.alamy.com/search.html?qt='+q.replace(' ','%20')
            try:
                await pg.goto(url,wait_until='domcontentloaded',timeout=60000)
                await asyncio.sleep(5)
                html=await pg.content()
                refs=sorted(set(re.findall(r'"ref":"([A-Z0-9]{6,})"', html)))
                by=sorted(set(re.findall(r'"byline":"([^"]+)"', html)))
                tot=re.search(r'Stock Photos and Images\s*\((\d+)\)', html)
                print('Q',q,'| refs',refs[:12],'| bylines',by[:6],'| total', tot.group(1) if tot else '?')
                for r in refs: out.setdefault(r,{'queries':[],'by':by})
                out.setdefault('_by_query',{}).setdefault(q,refs)
            except Exception as e:
                print('ERR',q,repr(e)[:100])
        await br.close()
    json.dump(out, open('alamy_multi.json','w'), indent=1)
    print('ALL REFS', sorted(k for k in out if k!='_by_query'))
asyncio.run(main())
