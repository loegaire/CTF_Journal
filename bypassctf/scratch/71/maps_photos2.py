import sys, time
from playwright.sync_api import sync_playwright
q=sys.argv[1]; tag=sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx=b.new_context(locale='en-US', viewport={'width':1400,'height':950},
        user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
    pg=ctx.new_page()
    pg.goto('https://www.google.com/maps/search/'+q.replace(' ','+')+'?hl=en', wait_until='domcontentloaded', timeout=60000); time.sleep(6)
    try:
        pg.get_by_text('See photos', exact=False).first.click(timeout=6000); time.sleep(5)
    except Exception as e: print("no see photos", e)
    urls=set()
    for i in range(25):
        cur=pg.evaluate('''() => Array.from(document.querySelectorAll('img')).map(i=>i.src).filter(s=>s&&(s.includes('googleusercontent')||s.includes('ggpht')))''')
        urls.update(cur)
        try:
            btn=pg.get_by_text('See more photos', exact=False).first
            if btn.is_visible(): btn.click(timeout=3000); time.sleep(3)
        except Exception: pass
        pg.mouse.wheel(0, 2000); time.sleep(1.2)
    urls=[u for u in urls if u]
    print("unique", len(urls))
    open(f'mp2_{tag}_urls.txt','w').write('\n'.join(urls))
    b.close()
