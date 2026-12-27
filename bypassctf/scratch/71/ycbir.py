import sys, json, time, urllib.parse, urllib.request, re, html
from pathlib import Path

UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'

def upload(path):
    boundary='----bnd1234567890'
    data=Path(path).read_bytes()
    body=b''
    body+=f'--{boundary}\r\nContent-Disposition: form-data; name="upfile"; filename="{Path(path).name}"\r\nContent-Type: image/png\r\n\r\n'.encode()+data+b'\r\n'
    body+=f'--{boundary}--\r\n'.encode()
    url='https://yandex.com/images/search?rpt=imageview&format=json&request=%7B%22blocks%22%3A%5B%7B%22block%22%3A%22b-page_type_search-by-image__link%22%7D%5D%7D'
    req=urllib.request.Request(url, data=body, headers={'User-Agent':UA,'Content-Type':f'multipart/form-data; boundary={boundary}'})
    r=json.loads(urllib.request.urlopen(req,timeout=60).read())
    p=r['blocks'][0]['params']
    return p['cbirId'], p['originalImageUrl']

def results(cbir):
    u=f'https://yandex.com/images/search?rpt=imageview&cbir_id={urllib.parse.quote(cbir,safe="")}'
    req=urllib.request.Request(u, headers={'User-Agent':UA,'Accept-Language':'en-US,en;q=0.9'})
    h=urllib.request.urlopen(req,timeout=60).read().decode('utf-8','replace')
    sts=re.findall(r'data-state="([^"]*)"', h)
    for s in sts:
        u2=html.unescape(s)
        if '"cbirSites"' in u2:
            try:
                j=json.loads(u2)
                return j['initialState']
            except Exception as e:
                pass
    return None

def report(name, path):
    cid,url=upload(path)
    ini=results(cid)
    print(f"===== {name} cbir={cid}")
    print("  url:",url)
    if not ini: print("  no state"); return
    print("  tags:", [t['text'] for t in ini.get('cbirTags',{}).get('tags',[])])
    ocr=ini.get('cbirOcr',{})
    print("  ocr:", ocr.get('plainText','')[:300])
    sites=ini.get('cbirSites',{}).get('sites',[])
    for i,s in enumerate(sites[:12]):
        print(f"   {i} {s.get('domain')} | {s.get('title','')[:90]} | {(s.get('originalImage') or {}).get('url','')[:80]}")
    sim=ini.get('cbirSimilar',{}).get('thumbs',[])
    print("  sim count:", len(sim))
    for i,t in enumerate(sim[:8]):
        print(f"    sim{i}: {t.get('title','')[:100]}")

if __name__=='__main__':
    for arg in sys.argv[1:]:
        name,path=arg.split('=',1)
        try: report(name,path)
        except Exception as e: print(name,'ERR',repr(e)[:200])
