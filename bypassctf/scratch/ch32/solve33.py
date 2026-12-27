import json, itertools
rec=json.load(open('scratch/ch32/page33.json'))
o=rec['observations']; p=o['p']; items=[v%p for v in o['items']]; moments=[m%p for m in o['moments']]
sols=[]
for sub in itertools.combinations(range(len(items)),5):
    vals=[items[i] for i in sub]
    ok=True
    for k in range(1,6):
        s=sum(pow(v,k,p) for v in vals)%p
        if s!=moments[k-1]: ok=False; break
    if ok: sols.append(list(sub))
print('sols',sols)
# check possible column subsets if no sols? brute force items by value
if not sols:
    # maybe moments are of powers over integer not mod? try mod only
    pass
if sols:
    open('scratch/ch32/result33.txt','w').write(json.dumps(sols[0],separators=(',',':')))
