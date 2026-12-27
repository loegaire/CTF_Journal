import os, json, base64, urllib.request, sys
key=os.environ['VILAO_API_KEY']
img=sys.argv[1] if len(sys.argv)>1 else 'wowww.png'
q=sys.argv[2] if len(sys.argv)>2 else "Analyze this photo for geolocation."
b=base64.b64encode(open(img,'rb').read()).decode()
body={
 "model":"claude-opus-4-8",
 "messages":[{"role":"user","content":[
   {"type":"text","text":q},
   {"type":"image_url","image_url":{"url":"data:image/png;base64,"+b}}
 ]}],
 "max_tokens":1200,
 "temperature":0.1
}
req=urllib.request.Request('https://api.vilao.ai/v1/chat/completions', data=json.dumps(body).encode(), headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
try:
    r=json.loads(urllib.request.urlopen(req, timeout=240).read())
    msg=r['choices'][0]['message']['content']
    if isinstance(msg,list): msg=''.join(x.get('text','') for x in msg)
    print(msg)
    open('vilao_out.txt','w').write(msg)
except Exception as e:
    print('ERR', repr(e)[:300])
    try: print(e.read()[:500])
    except: pass
