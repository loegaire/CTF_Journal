import re,json,itertools
from collections import Counter,defaultdict
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_058.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
d={e['name']:e['json'] for e in obj}
rc=d['relative-control.json']; br=d['beacon-ranges.json']
print("rc keys",rc.keys(),"br keys",br.keys())
print("frames",rc['frames'],"scales",rc['scales'],"genuine_per_pair",rc['genuine_per_pair'],"nties",len(rc['ties']))
print("stations",len(br['stations']),"genuine_ranges",br['genuine_ranges'],"bounds",br['bounds'])
pairs=defaultdict(list)
for tt in rc['ties']:
    pairs[tuple(sorted((tt['a'],tt['b'])))].append(tt)
print("pairs counts",{k:len(v) for k,v in sorted(pairs.items())})
print("frames per station",Counter(s['frame'] for s in br['stations']))
