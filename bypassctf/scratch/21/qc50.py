import sys, json, numpy as np
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('seq49_delta_answer.txt').read().strip()+"\n"+open('seq49_mosaic_answer.txt').read().strip()
blocks=chain.get_seq(50,prev)
fd={n:d for n,d in blocks[0][1]}
recv=json.loads(fd['receiver.json'])
sync=recv['sync']; codes=[np.array(c,dtype=float) for c in recv['chip_candidates']]
cap=np.frombuffer(fd['capture.i16'],dtype='<i2').astype(np.float64)
L=len(cap)
print("cap",L,"sync",sync,"ncode",len(codes),recv['start_interval'],recv['base_candidates'],recv['extra_period_candidates'],recv['payload_bytes'])
ps=np.concatenate([[0.0],np.cumsum(cap)])
def cstart(c): return 3*c + c//19
def clen(c): return 3 + (1 if (c+1)%19==0 else 0)
def despread_bit(mean,base,code,pol,t):
    acc=0.0
    for j in range(31):
        acc+=mean[base+31*t+j]*code[j]
    return 1 if acc*pol>0 else 0
S=[int(ch) for ch in sync]
best=[]
for s in range(0,513):
    # means for first 496 chips
    mean=np.empty(496)
    for c in range(496):
        a=s+cstart(c); b=a+clen(c)
        mean[c]=(ps[b]-ps[a])/(b-a)
    for ci,code in enumerate(codes):
        for pol in (1,-1):
            sc=0
            for t in range(16):
                b=despread_bit(mean,0,code,pol,t)
                sc+= (b==S[t])
            best.append((sc,s,ci,pol))
best.sort(reverse=True)
print("top 20 sync scores:")
for x in best[:20]: print("  ",x)
