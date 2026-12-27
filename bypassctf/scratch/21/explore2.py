import sys, struct, zlib, hashlib, itertools, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *
recs,repairs=load_plf(); cl=cluster_seq(recs)
h=load_hix(); ch=chosen_hix(h); r0=ch[0]
prefix=r0['s'][4:50]; target=r0['sha']

# global duplicate fragments across seqs?
seen=collections.defaultdict(list)
for seq in cl:
    for c in cl[seq]:
        seen[c[0]['frag']].append((seq,))
print("frags appearing in >1 cluster:", [(k.hex(),v) for k,v in seen.items() if len(v)>1][:5])

def med_lists(seq):
    cls=cl[seq]
    m0=[c[0]['frag'] for c in cls if c[0]['med']==0]
    m1=[c[0]['frag'] for c in cls if c[0]['med']==1]
    return m0,m1

# check constant XOR mask between med0 and med1 (using representative frags)
for seq in range(3):
    m0,m1=med_lists(seq)
    xs=[xor(a,b) for a in m0 for b in m1]
    cnt=collections.Counter(xs)
    print("seq",seq,"xor repeats:",cnt.most_common(3))

# brute force XOR assembly for seq0
seq=0; m0,m1=med_lists(seq)
# variants
def variants_for(seq):
    d={}
    for c in cl[seq]:
        m=c[0]['med']
        vs=[]
        for x in c:
            if x['frag'] not in vs: vs.append(x['frag'])
        d.setdefault(m,[]).append(vs)
    return d
v=variants_for(0)
print("variant counts med0", [len(x) for x in v[0]], "med1", [len(x) for x in v[1]])
hits=0
for perm0 in itertools.permutations(range(5)):
    for perm1 in itertools.permutations(range(5)):
        # variants
        C0=[v[0][i] for i in perm0]; C1=[v[1][i] for i in perm1]
        for c0 in itertools.product(*[range(len(x)) for x in C0]):
            A=b''.join(C0[i][c0[i]] for i in range(5))
            for c1 in itertools.product(*[range(len(x)) for x in C1]):
                B=b''.join(C1[i][c1[i]] for i in range(5))
                X=xor(A,B)
                if hashlib.sha256(prefix+X).digest()==target:
                    print("HIT XOR",perm0,c0,perm1,c1); hits+=1
                # also bitwise OR / AND
                O=bytes(a|b for a,b in zip(A,B))
                if hashlib.sha256(prefix+O).digest()==target:
                    print("HIT OR",perm0,c0,perm1,c1); hits+=1
print("hits",hits)
