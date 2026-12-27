import sys, time, re
from playwright.sync_api import sync_playwright
q=sys.argv[1]; tag=sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':950},
        user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://www.google.com/maps/search/'+q.replace(' ','+')+'?hl=en', wait_until='domcontentloaded', timeout=60000); time.sleep(6)
    # click photos
    for txt in ['See photos','Photos']:
        try:
            el=pg.get_by_text(txt, exact=False).first
            if el.is_visible(): el.click(timeout=5000); time.sleep(5); break
        except Exception as e: pass
    print("URL:", pg.url[:200])
    # scroll the photo panel
    for i in range(6):
        pg.mouse.wheel(0, 1500); time.sleep(1.5)
    urls=pg.evaluate('''() => Array.from(document.querySelectorAll('img')).map(i=>i.src).filter(s=>s&&(s.includes('googleusercontent')||s.includes('ggpht')))''')
    print("imgs:", len(urls))
    seen=[]
    for u in urls:
        if u not in seen: seen.append(u)
    print("unique:", len(seen))
    for u in seen[:40]: print(u[:160])
    open(f'mp_{tag}_urls.txt','w').write('\n'.join(seen))
    pg.screenshot(path=f'mp_{tag}.png')
    b.close()
