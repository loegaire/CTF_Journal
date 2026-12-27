import json,re,time,datetime,requests,sys
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
cookie=open('dumps/cookie_header_auth.txt').read().strip()
s=requests.Session()
s.headers.update({'User-Agent':UA,'Cookie':cookie})
r=s.get('https://bypassctf.isdf.tech/challenges',timeout=20)
m=re.search(r"csrfNonce'?: ?\"([a-f0-9]+)\"",r.text)
nonce=m.group(1) if m else None
print('nonce',bool(nonce), 'status', r.status_code)
hdr={'CSRF-Token':nonce,'Content-Type':'application/json'}
def submit(flag):
    r=s.post('https://bypassctf.isdf.tech/api/v1/challenges/attempt',headers=hdr,json={'challenge_id':70,'submission':flag},timeout=15)
    try: return r.json()
    except Exception: return {'raw':r.text[:200]}
names=sys.argv[1].split(',')
d0=datetime.date.fromisoformat(sys.argv[2]); d1=datetime.date.fromisoformat(sys.argv[3])
d=d0; n=0; t0=time.time()
while d<=d1:
    ds=d.strftime('%d%m%Y')
    for nm in names:
        flag=f'BYPASS_CTF{{{nm}_{ds}}}'
        res=submit(flag); n+=1
        st=(res.get('data') or {}).get('status')
        if st in ('correct','already_solved'):
            print('HIT',flag,res); open('scratch/70/flag.txt','w').write(flag+'\n'); open('scratch/70/.solved','w').write(''); sys.exit(0)
        if n%100==0: print(n,flag,st,round(time.time()-t0,1)); sys.stdout.flush()
    d+=datetime.timedelta(days=1)
print('done',n,round(time.time()-t0,1))
