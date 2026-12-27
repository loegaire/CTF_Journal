import re, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'}
def get(url, ref=None):
    h=dict(UA)
    if ref: h['Referer']=ref
    req=urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r: return r.read()
slugs=set()
def page(n):
    url=f'https://www.dafont.com/theme.php?cat=106&page={n}'
    try:
        h=get(url).decode('latin-1','ignore')
        return re.findall(r'href="([a-zA-Z0-9_\-]+)\.font"', h)
    except Exception as e:
        print('page fail',n,e); return []
with ThreadPoolExecutor(8) as ex:
    for res in ex.map(page, range(1,21)):
        slugs.update(res)
slugs=sorted(slugs)
print('slugs',len(slugs))
open('slugs.txt','w').write('\n'.join(slugs))
