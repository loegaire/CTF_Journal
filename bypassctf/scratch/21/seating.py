import sys; sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
import json
from z3 import *

data=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq2_seating.json'))
names=data['names']; cons=data['constraints']
print("names",names)
print("kinds",set(c['kind'] for c in cons))

def solve(gapmode, maxsol=3):
    xs={n:Int(n) for n in names}
    s=Solver()
    for n in names: s.add(xs[n]>=0, xs[n]<=9)
    s.add(Distinct([xs[n] for n in names]))
    for c in cons:
        a=xs[c['a']]; b=xs[c['b']]; k=c['kind']; v=c['value']
        if k=='distance': s.add(Abs(a-b)==v)
        elif k=='before': s.add(a<b)
        elif k=='parity': s.add(Abs(a-b)%2==v)
        elif k=='gap':
            if gapmode=='eq': s.add(Abs(a-b)==v)
            elif gapmode=='minus1': s.add(Abs(a-b)-1==v)
            elif gapmode=='le': s.add(Abs(a-b)<=v)
            elif gapmode=='ge': s.add(Abs(a-b)>=v)
        else: raise ValueError(k)
    sols=[]
    while len(sols)<maxsol and s.check()==sat:
        m=s.model()
        arr=[None]*10
        for n in names: arr[m[xs[n]].as_long()]=n
        sols.append(arr)
        s.add(Or([xs[n]!=m[xs[n]] for n in names]))
    return sols

for mode in ['eq','minus1','le','ge']:
    sols=solve(mode,3)
    print("mode",mode,"nsol",len(sols))
    for arr in sols[:3]:
        print("  ",','.join(arr))
