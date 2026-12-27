import sys, time
from playwright.sync_api import sync_playwright
pts=[
 ('Barabati Stadium Cuttack',20.4794,85.8739),
 ('Cuttack Railway Station',20.4695,85.8803),
 ('SCB Medical Cuttack',20.4775,85.8947),
 ('Shaniwar Wada Pune',18.5196,73.8553),
 ('AIT Pune Dighi',18.6430,73.8700),
 ('Pune Railway Station',18.5289,73.8744),
 ('Naidu Hospital Pune',18.5310,73.8740),
 ('Yerawada Jail Pune',18.5550,73.8880),
 ('Parvati Hill Pune',18.4990,73.8460),
 ('MG Road Pune',18.5150,73.8800),
]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx=b.new_context(locale='en-US', viewport={'width':1000,'height':700})
    pg=ctx.new_page()
    for name,lat,lon in pts:
        try:
            pg.goto(f'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat},{lon}&heading=0&pitch=0', wait_until='domcontentloaded', timeout=40000)
            time.sleep(3)
            t=pg.inner_text('body')[:500]
            avail = 'No Street View imagery available' not in t
            print(f"{name:28s} streetview={avail} | {t[:80].replace(chr(10),' ')}")
        except Exception as e:
            print(name,'ERR',repr(e)[:100])
    b.close()
