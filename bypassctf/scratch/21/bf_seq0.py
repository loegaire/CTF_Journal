import sys, itertools, hashlib, struct
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *

recs,repairs=load_plf()
cl=cluster_seq(recs)
h=load_hix()
ch=chosen_hix(h)
r0=ch[0]
print("chosen seq0 sec", r0['sec'], "sha", r0['sha'].hex(), "hdr4:50", r0['s'][4:50].hex())
prefix = r0['s'][4:50]  # seq|tick|id|prev

# build per-medium cluster list with variants
seq=0
meds={0:[],1:[]}
for c in cl[seq]:
    variants=[x['frag'] for x in c]
    # dedup variants
    uniq=[]
    for v in variants:
        if v not in uniq: uniq.append(v)
    m=c[0]['med']
    meds[m].append(uniq)

def check(payload):
    if hashlib.sha256(prefix+payload).digest()==r0['sha']:
        return True
    return False

def gen_options(m):
    # yields (perm_index_tuple, 80-byte data)
    cls=meds[m]
    n=len(cls)
    assert n==5,(m,n)
    for perm in itertools.permutations(range(n)):
        choices=[cls[i] for i in perm]
        for combo in itertools.product(*[range(len(c)) for c in choices]):
            yield perm, combo, b''.join(choices[k][combo[k]] for k in range(n))

opts={0:list(gen_options(0)), 1:list(gen_options(1))}
print("options per med", len(opts[0]), len(opts[1]))

found=[]
# A|B and B|A
for (p0,c0,A) in opts[0]:
    for (p1,c1,B) in opts[1]:
        for payload,label in ((A+B,'A|B'),(B+A,'B|A')):
            if check(payload):
                found.append((label,p0,c0,p1,c1))
                print("HIT",label,p0,c0,p1,c1)
# interleaved
for (p0,c0,A) in opts[0]:
    for (p1,c1,B) in opts[1]:
        inter=b''.join(A[i*16:(i+1)*16]+B[i*16:(i+1)*16] for i in range(5))
        if check(inter):
            found.append(('inter',p0,c0,p1,c1)); print("HIT inter",p0,c0,p1,c1)
        inter2=b''.join(B[i*16:(i+1)*16]+A[i*16:(i+1)*16] for i in range(5))
        if check(inter2):
            found.append(('inter2',p0,c0,p1,c1)); print("HIT inter2",p0,c0,p1,c1)
print("total hits", len(found))
