import sys, json, time
from playwright.sync_api import sync_playwright

url = open('lens_url.txt').read().strip()
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path='/usr/bin/google-chrome', args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
    ctx = browser.new_context(locale='en-US', user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36', viewport={'width':1400,'height':1000})
    page = ctx.new_page()
    page.goto(url, wait_until='domcontentloaded', timeout=60000)
    time.sleep(6)
    print("URL:", page.url)
    print("TITLE:", page.title())
    txt = page.inner_text('body')
    open('lens_page.txt','w').write(txt)
    print("TEXT LEN:", len(txt))
    print(txt[:3000])
    page.screenshot(path='lens_page.png', full_page=False)
    html = page.content()
    open('lens_page.html','w').write(html)
    browser.close()
