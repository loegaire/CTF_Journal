import time
from playwright.sync_api import sync_playwright
urls=[
 ('times_sq_api','https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=40.7580,-73.9855&heading=0&pitch=0'),
 ('eiffel_api','https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=48.8584,2.2945&heading=0&pitch=0'),
 ('pune_classic','https://www.google.com/maps/@18.5196,73.8553,3a,75y,90h,90t/data=!3m1!1e1'),
 ('nyc_classic','https://www.google.com/maps/@40.7580,-73.9855,3a,75y,90h,90t/data=!3m1!1e1'),
]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--use-gl=swiftshader','--enable-webgl'])
    ctx=b.new_context(locale='en-US', viewport={'width':1200,'height':800})
    pg=ctx.new_page()
    for name,u in urls:
        try:
            pg.goto(u, wait_until='domcontentloaded', timeout=45000); time.sleep(6)
            t=pg.inner_text('body')[:300].replace('\n',' | ')
            print("====",name,"URL:",pg.url[:120]); print("   ",t)
            pg.screenshot(path=f'panotest2_{name}.png')
        except Exception as e: print(name,"ERR",repr(e)[:100])
    b.close()
