import json, os, subprocess, glob, urllib.parse, re
cookie=open('dumps/cookie_header_auth.txt').read().strip()
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
os.makedirs('artifacts/files', exist_ok=True)
for p in sorted(glob.glob('dumps/challenges/*.json')):
    j=json.load(open(p))
    d=j.get('data',{})
    cid=d.get('id')
    for url in d.get('files',[]) or []:
        # filename is path part before query
        pathpart=url.split('?')[0]
        fname=os.path.basename(urllib.parse.unquote(pathpart))
        # make safe
        safe=re.sub(r'[^A-Za-z0-9._+-]','_',fname)
        outp=f'artifacts/files/{cid}_{safe}'
        if not os.path.exists(outp) or os.path.getsize(outp)==0:
            full='https://bypassctf.isdf.tech'+url if url.startswith('/') else url
            r=subprocess.run(['curl','-sS','-L','--max-time','120',full,'-H',f'User-Agent: {UA}','-H',f'Cookie: {cookie}','-o',outp],capture_output=True,text=True)
            print(cid, fname, os.path.getsize(outp) if os.path.exists(outp) else -1, r.stderr.strip()[:100])
        else:
            print(cid, fname, os.path.getsize(outp), 'exists')
