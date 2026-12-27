import json,time,urllib.request,urllib.error,base64,hmac,hashlib
B="http://20.207.193.56:8796"
def raw(method,path,data=None,hdrs=None,timeout=15):
    h=dict(hdrs or {})
    if isinstance(data,(dict,list)): data=json.dumps(data).encode(); h.setdefault("Content-Type","application/json")
    req=urllib.request.Request(B+path,data=data,headers=h,method=method)
    try:
        with urllib.request.urlopen(req,timeout=timeout) as r: return r.status,dict(r.headers),r.read().decode(errors="replace")
    except urllib.error.HTTPError as e: return e.code,dict(e.headers),e.read().decode(errors="replace")
    except Exception as e: return -1,{},str(e)
def show(label,*a,**k):
    st,h,b=raw(*a,**k)
    print(f"### {label}: {st}")
    for kk in ('Allow','Server','X-Release','Content-Type','Set-Cookie','Location'):
        if kk in h or kk.lower() in {x.lower():x for x in h}: pass
    print("  hdrs:",{k:v for k,v in h.items() if k.lower() in ('allow','server','x-release','content-type','set-cookie','location','www-authenticate')})
    print("  body:",b[:500].replace('\n','\\n'))
for p in ['/api/probe','/api/invite/accept','/api/login','/api/register','/dashboard','/']:
    show('OPTIONS '+p,'OPTIONS',p)
    time.sleep(0.35)
show('probe missing url','POST','/api/probe',{"x":1},hdrs={"Cookie":"ct_session=bad"})
time.sleep(0.35)
# no auth
show('probe noauth','POST','/api/probe',{"url":"http://orchestrator:9000/health"})
time.sleep(0.35)
# bad json
show('probe badjson','POST','/api/probe',b'{bad',hdrs={"Content-Type":"application/json","Cookie":"ct_session=bad"})
time.sleep(0.35)
# malformed jwt
for tok in ['a.b.c','!!!.@@@.###','eyJhbGciOiJIUzI1NiJ9.eyJyb2xlIjoib3BlcmF0b3IifQ.xx','']:
    show('probe token '+tok[:12],'POST','/api/probe',{"url":"http://orchestrator:9000/health"},hdrs={"Cookie":"ct_session="+tok})
    time.sleep(0.35)
