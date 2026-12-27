import json, hashlib
j=json.load(open('rec16_art0_0_observations.json'))
L=[(lab,sig) for lab,sig in j['locations']]
A=[(al,sig) for al,sig in j['aliases']]
matches=[]
for al,sig in A:
    cands=[lab for lab,bsig in L if sum(a!=b for a,b in zip(sig,bsig))==11]
    assert len(cands)==1, (al,cands)
    matches.append(cands[0])
assert len(set(matches))==len(L)
ans=",".join(matches)
print("ANSWER:",ans)
h=hashlib.sha256(ans.encode()).hexdigest()
print("sha",h,"MATCH",h==j['answer_sha256'])
assert h==j['answer_sha256']
open('p35_alias_ans.txt','w').write(ans)
