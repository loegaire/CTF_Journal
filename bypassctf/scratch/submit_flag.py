import json,re,subprocess,sys
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
def submit(cid,flag):
    cookie=open('dumps/cookie_header_auth.txt').read().strip()
    html=subprocess.run(['curl','-sS','--max-time','30','-H',f'User-Agent: {UA}','-H',f'Cookie: {cookie}','https://bypassctf.isdf.tech/challenges'],capture_output=True,text=True).stdout
    m=re.search(r"csrfNonce'?: ?\"([a-f0-9]+)\"",html); nonce=m.group(1) if m else None
    body=json.dumps({'challenge_id':int(cid),'submission':flag})
    r=subprocess.run(['curl','-sS','--max-time','30','-X','POST','https://bypassctf.isdf.tech/api/v1/challenges/attempt','-H',f'User-Agent: {UA}','-H',f'Cookie: {cookie}','-H',f'CSRF-Token: {nonce}','-H','Content-Type: application/json','-d',body],capture_output=True,text=True)
    try: return json.loads(r.stdout)
    except: return {'raw':r.stdout[:300]}
if __name__=='__main__':
    cid=sys.argv[1]; flag=sys.argv[2]
    print(json.dumps(submit(cid,flag)))
