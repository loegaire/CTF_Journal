import json, hashlib
d=json.load(open('scratch/archive/folio18.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
ops=o['operations']; term=o['terminal']; want=o['answer_sha256']
print('ops',len(ops),'ops list',ops,'terminal',term,'sha',want)
print('terminal len',len(term))
# parse ops entries length maybe 3 or 4? inspect
print('op lengths',set(len(x) for x in ops))
state=[int(v) for v in term]
# assume op [i,j,c]
for op in reversed(ops):
    if len(op)==3:
        i,j,cc=op
        state[i] -= cc * state[j]*state[j]
    else:
        print('unexpected op',op); break
print('initial state',state)
# verify forward
state2=state[:]
for op in ops:
    i,j,cc=op
    state2[i] += cc*state2[j]*state2[j]
print('forward matches terminal',state2==[int(v) for v in term])
ans=','.join(map(str,state))
print('ANSWER',ans)
print('sha',hashlib.sha256(ans.encode()).hexdigest(),'want',want,'match',hashlib.sha256(ans.encode()).hexdigest()==want)
if hashlib.sha256(ans.encode()).hexdigest()==want:
    open('scratch/archive/rec18_0_answer.txt','w').write(ans)
