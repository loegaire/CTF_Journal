import time
from playwright.sync_api import sync_playwright
pts=[('london','51.5100,-0.1320'),('sassoon','18.5240,73.8715'),('pune_stn','18.5280,73.8740'),('coep_nw','18.5286,73.8524')]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--use-gl=swiftshader','--enable-webgl'])
    ctx=b.new_context(locale='en-US', viewport={'width':1200,'height':800})
    pg=ctx.new_page()
    for name,ll in pts:
        try:
            pg.goto(f'https://www.google.com/maps/@{ll},3a,75y,90h,90t/data=!3m1!1e1?hl=en', wait_until='domcontentloaded', timeout=60000)
            time.sleep(9)
            print("====",name,"| URL:", pg.url[:180])
            print("   TEXT:", pg.inner_text('body')[:160].replace('\n',' | '))
            pg.screenshot(path=f'pcl_{name}.png')
        except Exception as e: print(name,'ERR',repr(e)[:90])
    b.close()
