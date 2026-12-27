import json, subprocess, os, time

cookie=open('dumps/cookie_header_auth.txt').read().strip()
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
ch=json.load(open('dumps/challenges_list.json'))
os.makedirs('dumps/challenges', exist_ok=True)
for x in ch['data']:
    cid=x['id']
    p=f'dumps/challenges/{cid}.json'
    if not os.path.exists(p) or os.path.getsize(p)<20:
        r=subprocess.run(['curl','-sS','--max-time','30',f'https://bypassctf.isdf.tech/api/v1/challenges/{cid}',
                          '-H','Accept: application/json','-H',f'User-Agent: {UA}','-H',f'Cookie: {cookie}'],capture_output=True,text=True)
        open(p,'w').write(r.stdout)
        time.sleep(0.15)
    try:
        j=json.load(open(p))
        d=j.get('data',{})
        print(f"=== {cid} [{d.get('category')}] {d.get('name')} worth={d.get('value')} solves={d.get('solves')} ===")
        print("files:", d.get('files'))
        print("conn:", (d.get('connection_info') or '')[:200])
        print("desc:", (d.get('description') or '')[:500].replace('\n',' | '))
    except Exception as e:
        print("ERR", cid, e, open(p).read()[:200])
