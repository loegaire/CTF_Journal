import os, zipfile, urllib.request, sys
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'}
slugs=set()
for f in sys.argv[1:]:
    for s in open(f):
        s=s.strip()
        if s: slugs.add(s)
existing=set(x.split('__')[0] for x in os.listdir('ttf')) if os.path.isdir('ttf') else set()
slugs=sorted(s for s in slugs if s not in existing)
print('to fetch', len(slugs), flush=True)
os.makedirs('ttf2', exist_ok=True)
os.makedirs('zips2', exist_ok=True)
def work(slug):
    for variant in (slug.replace('-','_'), slug):
        try:
            req=urllib.request.Request(f'https://dl.dafont.com/dl/?f={variant}', headers=UA)
            d=urllib.request.urlopen(req, timeout=25).read()
            if d[:2]==b'PK':
                z=zipfile.ZipFile(__import__('io').BytesIO(d)); n=0
                for nm in z.namelist():
                    if nm.lower().endswith(('.ttf','.otf')):
                        out='ttf2/'+slug+'__'+os.path.basename(nm).replace(' ','_')
                        if not os.path.exists(out):
                            open(out,'wb').write(z.read(nm)); n+=1
                return (slug, n)
        except Exception:
            pass
    return (slug, -1)
done=0
with ThreadPoolExecutor(12) as ex:
    for slug,n in ex.map(work, slugs):
        done+=1
        if done%200==0: print(done, flush=True)
print('DONE', flush=True)
