import base64, json, os, sys, time, requests

def run(model, prompt, image_path, key_name='NVIDIA_API_KEY', max_tokens=1500, timeout=150, mime='image/jpeg'):
    key = os.environ[key_name]
    b64 = base64.b64encode(open(image_path,'rb').read()).decode()
    body = {
        "model": model,
        "messages": [{"role":"user","content":[
            {"type":"text","text":prompt},
            {"type":"image_url","image_url":{"url":f"data:{mime};base64,{b64}"}}
        ]}],
        "max_tokens": max_tokens,
        "temperature": 0.0,
        "stream": True,
    }
    t0=time.time()
    r = requests.post("https://integrate.api.nvidia.com/v1/chat/completions",
        json=body, headers={"Authorization":f"Bearer {key}"}, stream=True, timeout=(15, timeout))
    print(f"status {r.status_code} after {time.time()-t0:.1f}s", flush=True)
    if r.status_code != 200:
        print(r.text[:1000]); return
    content=[]; reasoning=[]
    for line in r.iter_lines():
        if not line: continue
        if line.startswith(b'data: '):
            payload=line[6:]
            if payload.strip()==b'[DONE]': break
            try: d=json.loads(payload)
            except Exception: continue
            delta=d.get('choices',[{}])[0].get('delta',{})
            if delta.get('content'):
                content.append(delta['content']); print(delta['content'], end='', flush=True)
            if delta.get('reasoning_content'):
                reasoning.append(delta['reasoning_content'])
    print(f"\n--- done in {time.time()-t0:.1f}s", flush=True)
    open(f'/home/thinh/ctf/bypassctf/scratch/70/out_{model.replace("/","_")}_{int(t0)}.txt','w').write(''.join(content)+'\n\nREASONING:\n'+''.join(reasoning)[:4000])

if __name__=='__main__':
    model=sys.argv[1]; prompt=sys.argv[2]; path=sys.argv[3]
    key=sys.argv[4] if len(sys.argv)>4 else 'NVIDIA_API_KEY'
    run(model, prompt, path, key)
