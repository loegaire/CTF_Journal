import sys, zlib, hashlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/29')
from chainlib import unseal, parse_record

bad_ties=sorted(['12T11','34T07','12T02','01T11','03T11','01T02','01T07','23T07','12T07','14T02','23T02','23T11','14T07','03T07','34T11','34T02','14T11','03T02'])
altered=['S00','S09','S13']
nonfit18=['S00','S06','S07','S08','S09','S10','S12','S13','S15','S16','S17','S18','S27','S28','S29','S32','S33','S34']
ans2=open('p22_scans_ans.txt').read()
beacon="158,-380,-506"

variants={}
for name,rids in [('altered3',altered),('nonfit18',nonfit18)]:
    a1=beacon+'|'+','.join(bad_ties)+'|'+','.join(rids)
    variants[name]=a1+'\n'+ans2
    # variant with just IDs no S prefix?
print("Try variants; lengths:", {k:len(v) for k,v in variants.items()})
for name,prev in variants.items():
    try:
        pt=unseal(12, prev.encode())
        print("SUCCESS",name,"plain_len",len(pt))
        t,arts=parse_record(12,pt)
        print(t,[a['name'] for a in arts])
        open('prev_12.txt','w').write(prev)
        open('p20_relframe_ans.txt','w').write(variants[name].split('\n')[0])
        break
    except Exception as e:
        print("FAIL",name,type(e).__name__,e)
