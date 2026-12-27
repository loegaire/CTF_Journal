import wave, json, numpy as np
card=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq7_terminal-card.json'))
def load(path):
    w=wave.open(path,'rb'); n=w.getnframes(); rate=w.getframerate()
    raw=w.readframes(n); w.close()
    return rate, np.frombuffer(raw,dtype='<i2').astype(np.float64)
rate,tr=load('/home/thinh/ctf/bypassctf/scratch/21/seq7_training.wav')
print("training len",len(tr),"per symbol",len(tr)/32)
dur=len(tr)//32
cands=card['nominal_frequency_candidates']; r=624/640  # actual/nominal
meas=[f/r for f in cands]  # measured = nominal / r
print("r",r,"measured cands",[round(x,2) for x in meas[:5]],"...")

def dft(x, freqs):
    n=np.arange(len(x)); out=[]
    for f in freqs:
        out.append(abs(np.dot(x,np.exp(-2j*np.pi*f*n/rate))))
    return np.array(out)
alpha=card['alphabet']; tsym=card['training_symbols']
codebook={}
for i,ch in enumerate(tsym):
    seg=tr[i*dur:(i+1)*dur]
    e=dft(seg, meas)
    order=np.argsort(e)[::-1]
    i1,i2=int(order[0]),int(order[1])
    f1,f2=meas[i1],meas[i2]
    # convert measured to nominal: nominal = measured * r
    n1=round(f1*r,2); n2=round(f2*r,2)
    print(f"sym {i:2d} {ch} top: {e[order[0]]:.0f}@{f1:.2f}Hz(nom {n1}), {e[order[1]]:.0f}@{f2:.2f}Hz(nom {n2}), ratio3/1 {e[order[2]]/e[order[0]]:.3f}")
    codebook[ch]=(min(n1,n2), max(n1,n2))
print("codebook size",len(codebook),"distinct pairs",len(set(codebook.values())))
# check all pairs are distinct and candidates
pairs=set(codebook.values())
print("all pairs distinct:",len(pairs)==len(tsym))
