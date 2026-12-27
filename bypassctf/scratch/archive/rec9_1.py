import json, hashlib, itertools
d=json.load(open('scratch/archive/folio09.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
p=o['p']; probes=o['probes']; prog=o['program']; terminal=o['terminal']; want=o['answer_sha256']
print('p',p,'prog len',len(prog),'terminal',terminal,'sha',want)
from collections import defaultdict
by=defaultdict(list)
for L,x,y in probes: by[L].append((x,y))
aff={}
for L,pts in by.items():
    best=(0,None)
    for (x1,y1),(x2,y2) in itertools.combinations(pts,2):
        if (x2-x1)%p==0: continue
        m=(y2-y1)*pow((x2-x1)%p,-1,p)%p
        b=(y1-m*x1)%p
        if m==0: continue
        good=sum(1 for x,y in pts if (m*x+b)%p==y%p)
        if good>best[0]: best=(good,(m,b))
    aff[L]=best[1]
    print(L,'good',best[0],'of',len(pts),'m,b',best[1])
def apply_seq(x,seq):
    for L in seq:
        m,b=aff[L]; x=(m*x+b)%p
    return x
def inv_aff(L,y):
    m,b=aff[L]; return (y-b)*pow(m,-1,p)%p
def invert_seq(y,seq):
    for L in reversed(seq):
        y=inv_aff(L,y)
    return y
for name,seq in [('forward_string_order',prog),('reverse_order',prog[::-1])]:
    x0=invert_seq(terminal,seq)
    print(name,'x0',x0,'reapply',apply_seq(x0,seq),'sha',hashlib.sha256(str(x0).encode()).hexdigest()==want)
    if hashlib.sha256(str(x0).encode()).hexdigest()==want:
        open('scratch/archive/rec9_1_answer.txt','w').write(str(x0))
# Check whether probes exact
print('all maps exact on all probes?',all((aff[L][0]*x+aff[L][1])%p==y%p for L,x,y in probes))
