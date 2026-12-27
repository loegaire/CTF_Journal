import re, urllib.request, os, sys
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'}
skus=[s.strip() for s in open('slugs2.txt') if s.strip()]
def get(url):
    req=urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r: return r.read()
os.makedirs('woff2', exist_ok=True)
def work(slug):
    try:
        css=get('https://fonts.cdnfonts.com/css/'+slug).decode('utf-8','ignore')
    except Exception as e: return (slug, 'cssfail')
    urls=re.findall(r"url\('([^']+\.woff[^']*)'\)", css)
    if not urls: return (slug,'nourl')
    # pick the first regular one
    ok=0
    for i,u in enumerate(urls[:2]):
        fn=f'woff2/{slug}__{i}.woff2'
        if os.path.exists(fn): ok+=1; continue
        try:
            d=get(u)
            open(fn,'wb').write(d); ok+=1
        except Exception as e: pass
    return (slug, f'{ok}ok')
with ThreadPoolExecutor(10) as ex:
    res=list(ex.map(work, skus))
from collections import Counter
print(Counter(r[1] for r in res))
