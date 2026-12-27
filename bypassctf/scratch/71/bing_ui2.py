import time, urllib.parse
from playwright.sync_api import sync_playwright
yurl=open('yurl.txt').read().strip()
urls=[
 'https://www.bing.com/images/searchbyimage?cbir=sbi&imgurl='+urllib.parse.quote(yurl,safe=''),
 'https://www.bing.com/images/search?view=detailv2&iss=sbi&form=SBIVSP&sbisrc=UrlPaste&q=imgurl:'+urllib.parse.quote(yurl,safe=''),
]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':1000},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36 Edg/124.0')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    for i,u in enumerate(urls):
        pg=ctx.new_page()
        pg.goto(u, wait_until='domcontentloaded', timeout=60000)
        time.sleep(10)
        print("====", i, "URL:", pg.url[:300])
        print("TITLE:", pg.title()[:120])
        txt=pg.inner_text('body')
        open(f'bing_ui2_{i}.txt','w').write(txt); open(f'bing_ui2_{i}.html','w').write(pg.content())
        print("TEXT len",len(txt)); print(txt[:1200])
        pg.screenshot(path=f'bing_ui2_{i}.png')
        pg.close()
    b.close()
