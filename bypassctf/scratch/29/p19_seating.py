import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import sys; sys.path.insert(0, "/home/thinh/.local/lib/python3.14/site-packages")
import json
from z3 import *
from chainlib import parse_record
plain=open('chunk10_plain.bin','rb').read()
title,arts=parse_record(10,plain)
j=arts[1]['obs'][0]['json']
names=j['names']; cons=j['constraints']
P={n:Int('p_'+n) for n in names}
s=Solver()
for n in names: s.add(P[n]>=0, P[n]<=9)
s.add(Distinct([P[n] for n in names]))
for c in cons:
    a,b=P[c['a']],P[c['b']]; v=c['value']; k=c['kind']
    d=Abs(a-b)
    if k=='distance': s.add(d==v)
    elif k=='before': s.add(a<b)
    elif k=='parity': s.add(d%2==v)
    elif k=='gap': s.add(d>=v)
print("check:", s.check())
m=s.model()
pos={n:m.evaluate(P[n]).as_long() for n in names}
arr=[None]*10
for n,p in pos.items(): arr[p]=n
print("arrangement:", arr)
print("sha check not available; trying uniqueness")
s.add(Or([P[n]!=pos[n] for n in names]))
print("second check:", s.check())
# save answer in slot order
ans=",".join(arr)
print("ANSWER:", ans)
open('p19_seating_ans.txt','w').write(ans)
