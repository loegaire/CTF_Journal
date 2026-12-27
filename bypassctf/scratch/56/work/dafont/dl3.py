import os, zipfile, urllib.request
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'}
slugs=[s.strip() for s in open('bad.txt') if s.strip()]
def work(slug):
    for variant in (slug.replace('-','_'), slug):
        try:
            req=urllib.request.Request(f'https://dl.dafont.com/dl/?f={variant}', headers=UA)
            d=urllib.request.urlopen(req, timeout=30).read()
            if d[:2]==b'PK':
                open(f'zips/{slug}.zip','wb').write(d)
                z=zipfile.ZipFile(f'zips/{slug}.zip'); n=0
                for nm in z.namelist():
                    if nm.lower().endswith(('.ttf','.otf')):
                        out='ttf/'+slug+'__'+os.path.basename(nm).replace(' ','_')
                        if not os.path.exists(out):
                            open(out,'wb').write(z.read(nm)); n+=1
                return (slug,f'{n}ttf')
        except Exception as e:
            pass
    return (slug,'fail')
with ThreadPoolExecutor(8) as ex:
    res=list(ex.map(work, slugs))
from collections import Counter
print(Counter(r[1] for r in res))
