import urllib.request, urllib.parse, json, sys, time
q = sys.argv[1]
url='https://overpass-api.de/api/interpreter'
data=urllib.parse.urlencode({'data':q}).encode()
req=urllib.request.Request(url, data=data, headers={'User-Agent':'ctf-research/1.0'})
for attempt in range(3):
    try:
        r=urllib.request.urlopen(req, timeout=90)
        raw=r.read().decode('utf-8','replace')
        print(raw[:200])
        j=json.loads(raw)
        for el in j.get('elements',[]):
            tags=el.get('tags',{})
            print(el.get('type'), el.get('id'), tags.get('name'), tags.get('name:en'), tags.get('amenity'), tags.get('healthcare'), el.get('lat'), el.get('lon'), el.get('center'))
        break
    except Exception as e:
        print("err",repr(e)[:200]); time.sleep(10)
