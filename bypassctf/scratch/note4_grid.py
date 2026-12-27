import sys, json, random
from fractions import Fraction
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch')
from notebook48 import load, page_decrypt

data=load(); nb=data['notebook']
ans3=json.load(open('/home/thinh/ctf/bypassctf/scratch/n3_answer.json'))['3']
n4=page_decrypt(nb,4,ans3)
pj=[e for e in n4['evidence'] if e['name']=='projection.json'][0]['json']
W,H,M=pj['width'],pj['height'],pj['max_cell']
rt,ct=pj['row_totals'],pj['column_totals']
ms=pj['measurements']
N=W*H

def solve_gauss(rows):
    A=[([Fraction(v) for v in c], Fraction(v)) for c,v in rows]
    piv=[]; r=0
    for col in range(N):
        pr=None
        for i in range(r,len(A)):
            if A[i][0][col]!=0: pr=i; break
        if pr is None: continue
        A[r],A[pr]=A[pr],A[r]
        pv=A[r][0][col]
        A[r]=([v/pv for v in A[r][0]], A[r][1]/pv)
        for i in range(len(A)):
            if i!=r and A[i][0][col]!=0:
                f=A[i][0][col]
                A[i]=([a-f*b for a,b in zip(A[i][0],A[r][0])], A[i][1]-f*A[r][1])
        piv.append(col); r+=1
        if r==N: break
    if r<N: return None
    for i in range(r,len(A)):
        if all(v==0 for v in A[i][0]) and A[i][1]!=0: return None
    x=[None]*N
    for i,col in enumerate(piv): x[col]=A[i][1]
    return x

def unit(idx): return [1 if j==idx else 0 for j in range(N)]

def roweq(r): return [1 if j//W==r else 0 for j in range(N)]
def coleq(c): return [1 if j%W==c else 0 for j in range(N)]
trusted=[(roweq(r), rt[r]) for r in range(H)]+[(coleq(c), ct[c]) for c in range(W)]
projs=[(m['mask'], m['reading'], m['id']) for m in ms]
random.seed(7)
found=None
for attempt in range(400):
    sample=random.sample(projs, 24)
    rows=trusted+[(m,r) for m,r,_ in sample]
    x=solve_gauss(rows)
    if x is None: continue
    if any(v.denominator!=1 for v in x): continue
    xi=[int(v) for v in x]
    if any(v<0 or v>M for v in xi): continue
    viol=[pid for msk,rd,pid in projs if sum(msk[j]*xi[j] for j in range(N))!=rd]
    if len(viol)<=7:
        found=(xi,viol,attempt); break
if found:
    xi,viol,att=found
    print(f'attempt {att}: grid={"".join(map(str,xi))} violations={len(viol)} {sorted(viol)}')
    print('rows ok:', [sum(xi[r*W:(r+1)*W]) for r in range(H)]==rt)
    print('cols ok:', [sum(xi[c::W]) for c in range(W)]==ct)
    if len(viol)==7:
        damaged=sorted(viol, key=lambda z:(z[0],int(z[1:])))
        ans4=f"{''.join(map(str,xi))}|{','.join(damaged)}"
        print('ANSWER4:', ans4)
        json.dump({'4':ans4}, open('/home/thinh/ctf/bypassctf/scratch/n4_answer.json','w'))
else:
    print('no solution found in 400 attempts')
