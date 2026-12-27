import wave, json, math, zlib, hashlib
import numpy as np

def load_wav(path):
    w=wave.open(path,'rb'); n=w.getnframes(); nch=w.getnchannels(); rate=w.getframerate()
    raw=w.readframes(n); w.close()
    return rate, np.frombuffer(raw,dtype='<i2').astype(np.float64).reshape(-1,nch)

card=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/receiver-card.json'))
alpha=card['alphabet']; low=card['low_nominal_hz']; high=card['high_nominal_hz']
sync=card['sync']; payload_n=card['payload_symbols']; start_lo,start_hi=card['start_interval']
rate, rec = load_wav('/home/thinh/ctf/bypassctf/scratch/21/receiver.wav')
D = rec[:,0]-rec[:,1]; N=len(D)
r=41/40
low_a=[f/r for f in low]; high_a=[f/r for f in high]
durs=[656,820]
NSYM=len(sync)+payload_n+7

def dft_energies(x, freqs):
    n=np.arange(len(x))
    out=[]
    for f in freqs:
        out.append(abs(np.dot(x, np.exp(-2j*np.pi*f*n/rate))))
    return np.array(out)

def decode_symbol(seg):
    el=dft_energies(seg, low_a); eh=dft_energies(seg, high_a)
    return alpha[int(np.argmax(el))*8+int(np.argmax(eh))]

def decode_all(start, order):
    pos=start; out=[]
    for i in range(NSYM):
        d=durs[(i+order)%2]
        if pos+d>N: return None
        out.append(decode_symbol(D[pos:pos+d])); pos+=d
    return ''.join(out)

results={}
for order in (0,1):
    for start in range(start_lo,start_hi+1):
        s=decode_all(start,order)
        if s is None: continue
        if s[:len(sync)]==sync:
            results.setdefault((order,s),[]).append(start)
print("distinct decodings with sync match:")
for (order,s),starts in results.items():
    print("order",order,"starts",starts[0],"..",starts[-1],"count",len(starts))
    print("  symbols:",s)
    msg=s[len(sync):len(sync)+payload_n]; crc7=s[-7:]
    print("  message:",msg)
    print("  crc7:",crc7)

# verify CRC on the distinct messages
alpha_idx={c:i for i,c in enumerate(alpha)}
def b32val(s):
    v=0
    for c in s: v=v*32+alpha_idx[c]
    return v
for (order,s),starts in results.items():
    msg=s[len(sync):len(sync)+payload_n]; crc7=s[-7:]; v=b32val(crc7)
    print("="*60)
    print("order",order,"msg",msg,"crcval",hex(v))
    cands={
      'ascii_msg': zlib.crc32(msg.encode()),
      'idx_bytes': zlib.crc32(bytes(alpha_idx[c] for c in msg)),
      'bitpack': None,
    }
    # bitpack 48 symbols *5 bits MSB-first
    bits=''.join(format(alpha_idx[c],'05b') for c in msg)
    bb=int(bits,2).to_bytes(len(bits)//8,'big')
    cands['bitpack']=zlib.crc32(bb)
    cands['sync+msg_ascii']=zlib.crc32((sync+msg).encode())
    cands['msg_idx_plus_sync']=zlib.crc32(bytes(alpha_idx[c] for c in sync+msg))
    for k,val in cands.items():
        if val is not None: print("  ",k,hex(val&0xffffffff),"MATCH" if (val&0xffffffff)==v else "")
