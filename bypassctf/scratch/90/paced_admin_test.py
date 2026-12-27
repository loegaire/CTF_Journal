import subprocess, time, sys
B="http://20.207.193.56:8800"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
def curl(path, data=None, timeout=12):
    cmd=['curl','-sS','--max-time',str(timeout),'-A',UA,'-o','/tmp/pt','-w','%{http_code}','--connect-timeout','5']
    if data is not None:
        cmd += ['-H','Content-Type: application/x-www-form-urlencoded','--data-urlencode',f'user={data[0]}','--data-urlencode',f'pass={data[1]}']
    cmd.append(B+path)
    r=subprocess.run(cmd,capture_output=True,text=True)
    try: body=open('/tmp/pt').read()[:120]
    except: body=''
    return r.stdout.strip() or '000', body, r.stderr.strip()[:60]
# wait for recovery up to 15 min
for i in range(30):
    code,_,err=curl('/robots.txt', timeout=6)
    if code=='200':
        print('RECOVERED at poll',i, flush=True); break
    print('wait',i,code,err, flush=True); time.sleep(30)
else:
    print('NOT RECOVERED'); sys.exit(1)
# baseline two GETs
for i in range(2):
    c,b,e=curl('/robots.txt'); print('baseline GET', i, c, e, flush=True); time.sleep(4)
# one admin login wrong creds
c,b,e=curl('/api/admin/login', data=('admin','wrongpass_xyz')); print('admin login ->', c, b, e, flush=True)
time.sleep(4)
# check GET after admin login
for i in range(3):
    c,b,e=curl('/robots.txt'); print('post-admin GET', i, c, e, flush=True)
    if c!='200': break
    time.sleep(5)
