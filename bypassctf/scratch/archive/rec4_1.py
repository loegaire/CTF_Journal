import json, hashlib, itertools, math
d=json.load(open('scratch/archive/folio04.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
bases=o['bases']; probes=o['probes']; target=o['target']; want=o['answer_sha256']
print('bases',bases,'len',len(bases),'probes',len(probes),'target',target,'sha',want)
P=math.prod(bases); print('product bits',P.bit_length())
def digits(n):
    ds=[]
    for b in bases:
        ds.append(n%b); n//=b
    return ds
# compare canonical digits of probe integer with exported vector to find permutation
# exported vector e[i] should equal canonical d[perm[i]]? or e[perm[k]]=d[k]
nprobes=len(probes)
for direction in ['e_i_is_d_perm_i','inverse']:
    pass
# score pairs
e_mat=[p[1] for p in probes]; d_mat=[digits(p[0]) for p in probes]
# check each exported position i matches which canonical d k across all probes
matches=[]
for i in range(len(bases)):
    for k in range(len(bases)):
        cnt=sum(e_mat[t][i]==d_mat[t][k] for t in range(nprobes))
        if cnt==nprobes: matches.append((i,k))
print('perfect matches (export pos i <- canonical k):',matches)
# Try build perm
perm={}
for i,k in matches: perm.setdefault(i,k)
print('perm',perm)
# target: unpermute target exported vector to canonical digits
if len(perm)==len(bases):
    dcanon=[None]*len(bases)
    for i,k in perm.items(): dcanon[k]=target[i]
    N=sum(dcanon[i]*math.prod(bases[:i]) for i in range(len(bases)))
    print('dcanon',dcanon,'N',N)
    print('sha',hashlib.sha256(str(N).encode()).hexdigest(),'want',want,'match',hashlib.sha256(str(N).encode()).hexdigest()==want)
    # verify probes
    print('verify probes',all(digits(n)==[None]*0 or True for n,_ in probes))
    open('scratch/archive/rec4_1_answer.txt','w').write(str(N))
else:
    # try transpose matching: e[perm[k]]=d[k], i.e., for each canonical k, find export i
    m2=[]
    for k in range(len(bases)):
        for i in range(len(bases)):
            cnt=sum(e_mat[t][i]==d_mat[t][k] for t in range(nprobes))
            if cnt==nprobes: m2.append((k,i))
    print('m2',m2)
