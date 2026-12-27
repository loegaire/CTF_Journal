import asyncio, re, json, sys
from playwright.async_api import async_playwright
start=int(sys.argv[1]); end=int(sys.argv[2])
async def main():
    res={}
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path='/usr/bin/google-chrome',headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--ignore-certificate-errors'])
        ctx=await br.new_context(user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',locale='en-US',viewport={'width':1400,'height':1000})
        pg=await ctx.new_page()
        for iid in range(start,end+1):
            try:
                await pg.goto(f'https://www.alamy.com/x-image{iid}.html',wait_until='domcontentloaded',timeout=30000)
                await asyncio.sleep(1)
                title=(await pg.title())[:140]
                html=await pg.content()
                by=re.search(r'"byline":"([^"]+)"', html)
                dt=re.search(r'Date taken:\s*</?[^>]*>?([^<]+)', html)
                ref=re.search(r'RMID:([A-Z0-9]+)', html)
                res[iid]={'title':title,'by':by.group(1) if by else '','date':dt.group(1).strip() if dt else '','ref':ref.group(1) if ref else ''}
                mark=''
                if 'guardian' in title.lower() or 'kamakura' in title.lower() or 'buddhist' in title.lower() or 'brooklyn' in title.lower(): mark=' <<<'
                print(iid, res[iid]['ref'], res[iid]['by'][:20], res[iid]['date'][:20], title[:100], mark, flush=True)
            except Exception as e:
                print(iid, 'ERR', repr(e)[:80], flush=True)
        await br.close()
    json.dump(res, open(f'alamy_range_{start}_{end}.json','w'), indent=1)
asyncio.run(main())
