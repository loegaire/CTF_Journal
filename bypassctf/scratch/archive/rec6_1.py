import json, hashlib
d=json.load(open('scratch/archive/folio06.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
p=o['p']; coef=o['coefficients']; want=o['answer_sha256']
print('p',p,'coef',coef,'deg',len(coef)-1,'sha',want)
roots=[]
for x in range(p):
    v=0
    for a in reversed(coef): v=(v*x+a)%p
    if v==0: roots.append(x)
print('roots',roots,'count',len(roots))
roots.sort()
ans=','.join(map(str,roots))
print('sha',hashlib.sha256(ans.encode()).hexdigest(),'want',want,'match',hashlib.sha256(ans.encode()).hexdigest()==want)
if len(roots)==9:
    open('scratch/archive/rec6_1_answer.txt','w').write(ans)
