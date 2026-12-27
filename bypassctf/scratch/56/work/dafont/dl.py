import re, urllib.request, os, zipfile, io
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36',
    'Referer':'https://www.dafont.com/theme.php?cat=106'}
slugs=[s.strip() for s in open('slugs.txt') if s.strip()]
def work(slug):
    zp=f'zips/{slug}.zip'
    if not os.path.exists(zp):
        try:
            req=urllib.request.Request(f'https://dl.dafont.com/dl/?f={slug}', headers=UA)
            d=urllib.request.urlopen(req, timeout=30).read()
            open(zp,'wb').write(d)
        except Exception as e:
            return (slug,'fail')
    try:
        z=zipfile.ZipFile(zp)
        n=0
        for nm in z.namelist():
            if nm.lower().endswith(('.ttf','.otf')):
                out='ttf/'+slug+'__'+os.path.basename(nm).replace(' ','_')
                if not os.path.exists(out):
                    open(out,'wb').write(z.read(nm)); n+=1
        return (slug,f'{n}ttf')
    except Exception as e:
        return (slug,'badzip')
with ThreadPoolExecutor(10) as ex:
    res=list(ex.map(work, slugs))
from collections import Counter
print(Counter(r[1] for r in res))
