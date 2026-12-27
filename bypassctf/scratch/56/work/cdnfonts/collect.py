import re, urllib.request, urllib.parse, os, sys, time
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'}
def get(url):
    req=urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()
slugs=set()
terms=['western','cowboy','wild west','circus','carnival','saloon','rodeo','vintage','frontier','outlaw','sheriff','bandit','wood type','gothic','blackletter','tavern','whiskey','bourbon','buffalo','stagecoach','wagon','cactus','pistol','mustang','ranch','lasso','texas','poster','barnum','carousel','victorian','ornate','show','fair','old west','west','american','country','desert','frontier']
for t in terms:
    try:
        h=get('https://fonts.cdnfonts.com/search?q='+urllib.parse.quote(t)).decode('utf-8','ignore')
    except Exception as e:
        print('search fail', t, e); continue
    found=set(re.findall(r'href="/([a-z0-9-]+)\.font"', h))
    print(t, len(found))
    slugs |= found
slugs=sorted(slugs)
print('total slugs', len(slugs))
open('slugs.txt','w').write('\n'.join(slugs))
