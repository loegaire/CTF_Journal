import wave, json, math
import numpy as np

def load_wav(path):
    w=wave.open(path,'rb'); n=w.getnframes(); nch=w.getnchannels(); rate=w.getframerate()
    raw=w.readframes(n); w.close()
    a=np.frombuffer(raw,dtype='<i2').astype(np.float64).reshape(-1,nch)
    return rate, a

card=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/receiver-card.json'))
alpha=card['alphabet']; low=card['low_nominal_hz']; high=card['high_nominal_hz']
sync=card['sync']; payload_n=card['payload_symbols']
rate, rec = load_wav('/home/thinh/ctf/bypassctf/scratch/21/receiver.wav')
D = rec[:,0]-rec[:,1]
N=len(D)
r=41/40
low_a=[f/r for f in low]; high_a=[f/r for f in high]
durs=[656,820]
print("low_a",low_a); print("high_a",high_a)

def dft_energies(x, freqs):
    n=np.arange(len(x))
    out=[]
    for f in freqs:
        e=np.exp(-2j*np.pi*f*n/rate)
        v=np.dot(x,e)
        out.append(abs(v))
    return np.array(out)

def decode_symbol(seg):
    el=dft_energies(seg, low_a); eh=dft_energies(seg, high_a)
    row=int(np.argmax(el)); col=int(np.argmax(eh))
    return alpha[row*8+col], el, eh

def try_start(start, order):
    # order: 0 => first duration durs[0]=656; 1 => first durs[1]=820
    pos=start; out=[]
    for i in range(len(sync)):
        d=durs[(i+order)%2]
        if pos+d>N: return None
        ch,_,_=decode_symbol(D[pos:pos+d])
        out.append(ch); pos+=d
    return ''.join(out)

found=[]
for order in (0,1):
    for start in range(card['start_interval'][0], card['start_interval'][1]+1):
        s=try_start(start,order)
        if s==sync:
            found.append((start,order))
print("exact sync matches:",found)

if not found:
    # score matches
    best=[]
    for order in (0,1):
        for start in range(0,1001):
            s=try_start(start,order)
            if s is None: continue
            score=sum(1 for a,b in zip(s,sync) if a==b)
            best.append((score,start,order,s))
    best.sort(reverse=True)
    print("best sync scores:",best[:10])
