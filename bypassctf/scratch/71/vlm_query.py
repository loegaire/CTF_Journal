import sys, json, base64, urllib.request
img, q = sys.argv[1], sys.argv[2]
model = sys.argv[3] if len(sys.argv)>3 else 'qwen2.5vl:3b'
b=base64.b64encode(open(img,'rb').read()).decode()
body=json.dumps({'model':model,'prompt':q,'images':[b],'stream':False,'options':{'temperature':0.2,'num_predict':150}}).encode()
req=urllib.request.Request('http://127.0.0.1:11434/api/generate', data=body, headers={'Content-Type':'application/json'})
try:
    r=json.loads(urllib.request.urlopen(req, timeout=180).read())
    print(r.get('response','')[:1200])
except Exception as e:
    print('ERR', repr(e)[:200])
