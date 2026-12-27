import time, sys
from playwright.sync_api import sync_playwright
urls=[
 ('shaniwar_api','https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=18.5196,73.8553&heading=0&pitch=0'),
 ('shaniwar_emb','https://www.google.com/maps/embed?pb=!4v1700000000000!6m8!1m7!1sCAoSLEFGMVFpcE1!2m2!1d18.5196!2d73.8553!3f0!4f0!5f0.7820865974627469'),
 ('naidu_api','https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=18.5314,73.8689&heading=0&pitch=0'),
]
flags=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--ignore-gpu-blocklist','--enable-webgl']
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=flags)
    ctx=b.new_context(locale='en-US', viewport={'width':1280,'height':800})
    pg=ctx.new_page()
    for name,u in urls:
        try:
            pg.goto(u, wait_until='domcontentloaded', timeout=60000); time.sleep(12)
            t=pg.inner_text('body')[:400].replace('\n',' | ')
            print("====",name,"URL:",pg.url[:150]); print("   TEXT:",t)
            pg.screenshot(path=f'psw_{name}.png')
        except Exception as e: print(name,"ERR",repr(e)[:150])
    b.close()
