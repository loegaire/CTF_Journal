import json
from collections import Counter
rec=json.load(open('scratch/ch32/page20.json'))
o=rec['observations']; sums=o['pair_sums']; mn=o['minimum']; mx=o['maximum']; total=o['total']
rem=Counter(sums)
x=[None]*9
def assign(idx,val):
    # remove pair sums with all already assigned
    for j,y in enumerate(x):
        if y is not None:
            s=y+val
            if rem[s]<=0: raise ValueError(f'missing pair {y}+{val}={s} idx {idx}')
            rem[s]-=1
            if rem[s]==0: del rem[s]
    x[idx]=val
x[0]=mn; x[8]=mx
assign(8,mx) if False else None
# remove pair (0,8)
rem[mn+mx]-=1
if rem[mn+mx]==0: del rem[mn+mx]
assign(1,min(rem)-x[0])
assign(7,max(rem)-x[8])
assign(2,min(rem)-x[0])
assign(6,max(rem)-x[8])
assign(3,min(rem)-x[0])
assign(5,max(rem)-x[8])
assign(4,min(rem)-x[0])
print('x',x)
print('sorted?',x==sorted(x),'distinct?',len(set(x))==9)
print('sum',sum(x),'expected',total,'ok',sum(x)==total)
allpairs=sorted(x[i]+x[j] for i in range(9) for j in range(i+1,9))
print('pairs match',allpairs==sorted(sums),'rem empty',len(rem)==0)
if x==sorted(x) and sum(x)==total and allpairs==sorted(sums):
    open('scratch/ch32/result20.txt','w').write(json.dumps(x,separators=(',',':')))
