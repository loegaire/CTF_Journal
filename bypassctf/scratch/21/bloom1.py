import sys, json, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq36_oracle_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq36_trellis_answer.txt').read().strip()
blocks=chain.get_seq(37,prev)
rec,files=blocks[1]; fd={n:d for n,d in files}
sr=json.loads(fd['short-reads.json']); pr=json.loads(fd['paired-reads.json'])
L=sr['length']; k=sr['k']; depth=sr['nominal_depth']; anchor=sr['anchor']; reads=sr['reads']
comp=str.maketrans('ACGT','TGCA')
def rc(s): return s.translate(comp)[::-1]
cnt=collections.Counter(reads)
canon=collections.Counter()
for r,c in cnt.items(): canon[min(r,rc(r))]+=c
mult={kk:round(c/6) for kk,c in canon.items() if round(c/6)>=1}
print("classes with mult>=1:",len(mult),"total",sum(mult.values()))
# build structure
# state: current forward kmer w, remaining counts dict
# candidates for next base
B='ACGT'
# quick look: from anchor, deterministic walk until branch
def cands(w, rem):
    out=[]
    for b in B:
        nw=w[1:]+b
        c=min(nw,rc(nw))
        if rem.get(c,0)>0: out.append((b,nw,c))
    return out
rem=dict(mult)
w=anchor; c=min(w,rc(w))
assert rem.get(c,0)>0
rem[c]-=1
path=[w]
branchpts=0
steps=1
while steps<L:
    cs=cands(w,rem)
    if len(cs)!=1:
        branchpts+=1
        print("branch at step",steps,"kmer",w,"cands:",[(b,c,rem[c]) for b,nw,c in cs])
        # choose first to explore structure
        if not cs: print("DEAD END"); break
    b,nw,c=cs[0]
    rem[c]-=1
    w=nw; path.append(w); steps+=1
print("walked to steps",steps,"branchpoints",branchpts)
print("all mult used?",sum(rem.values())==0)
print("returned to anchor?",w==anchor)
