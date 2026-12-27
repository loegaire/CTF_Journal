import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, itertools
from chainlib import unseal
from p1_polyform import sols, obs as pobs, pieces as pdata

sol = sols[0]
road = open('p2_road_ans.txt').read()
json_ids = list(pdata.keys())
id_orders = {
 'sorted': sorted(sol),
 'json': [i for i in json_ids if i in sol],
 'revsorted': sorted(sol, reverse=True),
}
sort_mode = {
 'rowcol': lambda pts: sorted(pts, key=lambda rc:(rc[0],rc[1])),
 'colrow': lambda pts: sorted(pts, key=lambda rc:(rc[1],rc[0])),
}
fmt_mode = {
 'r.c': lambda rc: f"{rc[0]}.{rc[1]}",
 'c.r': lambda rc: f"{rc[1]}.{rc[0]}",
}
tried=0; hit=None
for sm,sk in sort_mode.items():
    for fm,fk in fmt_mode.items():
        for io,ids in id_orders.items():
            ans="|".join(pid+":"+",".join(fk(rc) for rc in sk(sol[pid])) for pid in ids)
            for order in ('p1p2','p2p1'):
                prev = (ans+"\n"+road) if order=='p1p2' else (road+"\n"+ans)
                tried+=1
                try:
                    plain=unseal(2, prev.encode())
                    print("SUCCESS", sm, fm, io, order, len(plain))
                    hit=(sm,fm,io,order,ans); break
                except Exception: pass
            if hit: break
        if hit: break
    if hit: break
print("tried", tried, "hit", bool(hit))
if hit:
    print(hit[:4]); open('p1_polyform_ans.txt','w').write(hit[4])
