import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json
from chainlib import unseal, parse_record
from p1_polyform import sols
sol = sols[0]
road = open('p2_road_ans.txt').read()

def canon(sol, swap=False, fmt="{a}.{b}"):
    parts=[]
    for pid in sorted(sol):
        pts=sorted(sol[pid])
        if swap: pts=[(c,r) for r,c in pts]
        parts.append(pid+":"+",".join(fmt.format(a=r,b=c) for r,c in pts))
    return "|".join(parts)

variants={
 'row.col': canon(sol, False),
 'col.row': canon(sol, True),
}
for name,a1 in variants.items():
    for sep in ["\n"]:
        for order in ['p1p2','p2p1']:
            prev = (a1+"\n"+road) if order=='p1p2' else (road+"\n"+a1)
            for dom in [b'BT']:
                try:
                    plain = unseal(2, prev.encode(), dom=dom)
                    print("SUCCESS", name, order, len(plain), plain[:120])
                    open('chunk2_plain.bin','wb').write(plain)
                except Exception as e:
                    print("fail", name, order, str(e)[:50])
