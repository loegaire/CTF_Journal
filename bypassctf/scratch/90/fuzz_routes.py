import urllib.request, urllib.error, concurrent.futures as cf, sys, time
B="http://20.207.193.56:8800"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
lsid=[l.split('\t')[-1].strip() for l in open('/tmp/lum3.txt') if 'lsid' in l][0]
H={'User-Agent':UA,'Cookie':'lsid='+lsid}
curated="""seller apply bulk activate activation activate-seller seller-activate review approve approval pending ledger internal staff admin login signin signup logout account refund wallet credit bond store stores seller/apply seller/activate seller/bond seller/status seller/review seller/approve applications application queue inventory stock manifest sign verify signature key keys secret debug health status config env metrics export import orders order products product users user me profile settings password reset bot report feedback contact upload files static js css api docs openapi.json swagger.json api-docs inside dashboard onboard onboarding invite invites token tokens activate-account verify-seller seller-application seller-applications seller-pending seller-review seller-onboarding seller/bond/pay pay pay-bond checkout purchase bond-pay seller/bond/confirm confirm review-application review-applications applications/review applications/approve application/approve application/review staff/review staff/applications admin/applications admin/review internal/ledger internal/flag internal/api ledger/api ledger/export ledger/balance wallet/credit wallet/refund refunds api/refund auth/scope scope whoami session sessions impersonate sudo elevate promote role roles grants permission permissions audit audit-log logs""".split()
with open('/home/thinh/SecLists/Discovery/Web-Content/api/api-endpoints.txt') as f:
    apiwords=[]
    for l in f:
        w=l.strip()
        if w.startswith('api/'): w=w[4:]
        if w and not w.startswith('#'): apiwords.append(w)
prefixes=['','/api','/api/seller','/api/admin','/api/staff','/internal','/staff']
targets=[]
for p in prefixes:
    for w in curated: targets.append(p+'/'+w)
for w in apiwords: targets.append('/api/'+w)
targets=sorted(set(targets))
print('targets',len(targets),flush=True)
def get(path):
    r=urllib.request.Request(B+path, headers=H)
    try:
        with urllib.request.urlopen(r, timeout=12) as resp:
            b=resp.read(400)
            return path, resp.status, b
    except urllib.error.HTTPError as e:
        return path, e.code, e.read(400)
    except Exception as e:
        return path, -1, str(e).encode()
hits=[]; t0=time.time(); done=0
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    for path,code,body in ex.map(get, targets):
        done+=1
        if code not in (404,):
            low=body.lower()
            txt=body.decode('utf8','replace')
            # skip generic 405? keep for inspection
            hits.append((code,path,txt[:160].replace('\n',' ')))
            print('HIT',code,path,'::',txt[:120].replace('\n',' '),flush=True)
        if done%200==0: print('progress',done,'/',len(targets),'%.0fs'%(time.time()-t0),flush=True)
print('DONE',len(hits),'hits in %.0fs'%(time.time()-t0))
