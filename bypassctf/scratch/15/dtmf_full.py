import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1)
N = len(sig)
LOW = [679.7, 751.0, 830.8, 917.9]
HIGH = [1181.0, 1303.1, 1442.2, 1592.3]

def goertzel(seg, f):
    n = len(seg)
    w = np.hanning(n)
    ph = np.exp(-2j*np.pi*(f/sr)*np.arange(n))
    return abs(np.dot(seg*w, ph))**2

def decode_block(seg):
    lp = [goertzel(seg,f) for f in LOW]
    hp = [goertzel(seg,f) for f in HIGH]
    li = int(np.argmax(lp)); hi = int(np.argmax(hp))
    conf = (lp[li]/(sum(lp)+1e-9), hp[hi]/(sum(hp)+1e-9))
    return li*4+hi, conf

def block_decode(off, blk=600):
    syms=[]
    for st in range(off, N-blk+1, blk):
        seg = sig[st+100:st+blk-100]
        v, c = decode_block(seg)
        syms.append(v)
    return syms

for off in [0, 50, 100, 150, 200]:
    syms = block_decode(off)
    s = ''.join('%X'%v for v in syms)
    print(f"off={off} n={len(syms)} first80={s[:80]}")
    if 'DABCA1' in s:
        print("   FOUND DABCA1 at symbol idx", s.index('DABCA1'), "sample", off+s.index('DABCA1')*600)
