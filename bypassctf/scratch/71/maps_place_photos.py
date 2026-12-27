import sys, time, re, json
from playwright.sync_api import sync_playwright
q=sys.argv[1]; tag=sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':950},
        user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    resp_urls=[]
    pg.on('response', lambda r: resp_urls.append(r.url) if 'googleusercontent' in r.url or 'ggpht' in r.url else None)
    pg.goto('https://www.google.com/maps/search/'+q.replace(' ','+')+'?hl=en', wait_until='domcontentloaded', timeout=60000); time.sleep(6)
    # click first result
    try:
        first=pg.query_selector('a.hfpxzc')
        if first: first.click(timeout=5000); time.sleep(6)
    except Exception as e: print("click err",e)
    html=pg.content()
    urls=set(re.findall(r'https://lh[0-9]\.googleusercontent\.com/[^"\\\s]+', html))
    urls.update(resp_urls)
    print("found", len(urls))
    for u in list(urls)[:25]: print(u[:160])
    open(f'mpp_{tag}_urls.txt','w').write('\n'.join(urls))
    pg.screenshot(path=f'mpp_{tag}.png')
    b.close()
