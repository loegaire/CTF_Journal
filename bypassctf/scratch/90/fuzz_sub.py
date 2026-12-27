import urllib.request, urllib.error, concurrent.futures as cf, time
B="http://20.207.193.56:8800"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
lsid=[l.split('\t')[-1].strip() for l in open('/tmp/lum3.txt') if 'lsid' in l][0]
CK='lsid='+lsid
words="""dashboard home panel review reviews applications application approve approved pending queue ledger flag flags internal staff admin seller sellers store stores stores/1 store/1 bulk manifest manifests sign signature sig verify key keys secret settings profile account accounts users user me orders order history wallet credit bond activate activation status api api/seller api/admin api/internal export import json data list all new edit update delete manage console ops audit logs dashboard/applications review/applications applications/pending seller-application seller-applications seller/apply seller/bulk seller/dashboard seller/review seller/pending seller/approve application/approve approve/1 review/1 internal/dashboard internal/applications internal/review internal/approve internal/ledger admin/dashboard admin/review admin/applications admin/login admin/approve staff/dashboard staff/review staff/applications staff/approve""".split()
prefixes=['/seller','/admin','/internal','/staff','/account']
methods=['GET','POST']
def call(path, method):
    data=b'{}' if method=='POST' else None
    h={'User-Agent':UA,'Cookie':CK}
    if data: h['Content-Type']='application/json'
    r=urllib.request.Request(B+path, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=15) as resp: return path, method, resp.status, resp.read(250)
    except urllib.error.HTTPError as e: return path, method, e.code, e.read(250)
    except Exception as e: return path, method, -1, str(e).encode()
targets=[(p+'/'+w, m) for p in prefixes for w in words for m in methods]
print('targets',len(targets),flush=True)
t0=time.time()
with cf.ThreadPoolExecutor(max_workers=6) as ex:
    futs=[ex.submit(call,p,m) for p,m in targets]
    for i,f in enumerate(cf.as_completed(futs)):
        path,method,code,body=f.result()
        if code not in (404,):
            print('HIT',code,method,path,'::',body.decode('utf8','replace')[:110].replace('\n',' '),flush=True)
print('done %.0fs'%(time.time()-t0))
